import os
import signal
import time
from typing import Optional

import psycopg
import redis
import structlog

from ai.config import PipelineConfig
from ai.detectors import DetectorPipeline
from ai.events import EventEmitter
from ai.ingestion import StreamIngestion
from ai.preprocessing import FramePreprocessor
from ai.trackers import TrackerManager

logger = structlog.get_logger()


class PipelineManager:
    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig.from_env()
        self.running = False
        self.redis_client: Optional[redis.Redis] = None
        self.db_conn: Optional[psycopg.Connection] = None
        self.streams: dict[int, StreamIngestion] = {}
        self.preprocessor = FramePreprocessor(
            motion_threshold=self.config.motion_threshold,
        )
        self.detectors: Optional[DetectorPipeline] = None
        self.trackers = TrackerManager()
        self.event_emitter: Optional[EventEmitter] = None

        self._frame_interval = 1.0 / self.config.inference_fps

    def start(self):
        logger.info('pipeline.starting')
        self.running = True
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        self._connect_services()
        self._load_cameras()
        self._init_models()
        self._run()

    def stop(self):
        logger.info('pipeline.stopping')
        self.running = False

        for stream in self.streams.values():
            stream.stop()

        if self.db_conn:
            self.db_conn.close()
        if self.redis_client:
            self.redis_client.close()

        logger.info('pipeline.stopped')

    def _signal_handler(self, signum, frame):
        self.stop()

    def _connect_services(self):
        self.redis_client = redis.from_url(self.config.redis_url)

        self.db_conn = psycopg.connect(
            host=self.config.postgres_host,
            port=self.config.postgres_port,
            dbname=self.config.postgres_db,
            user=self.config.postgres_user,
            password=self.config.postgres_password,
        )

        self.event_emitter = EventEmitter(self.redis_client)
        logger.info('pipeline.services_connected')

    def _load_cameras(self):
        with self.db_conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, rtsp_url, fps FROM cameras_camera WHERE is_active = true"
            )
            cameras = cur.fetchall()

        for cam_id, name, rtsp_url, fps in cameras:
            stream = StreamIngestion(cam_id, name, rtsp_url, fps)
            self.streams[cam_id] = stream
            stream.start()

        logger.info('pipeline.cameras_loaded', count=len(self.streams))

    def _init_models(self):
        self.detectors = DetectorPipeline(
            model_path=self.config.model_path,
            config=self.config,
        )
        logger.info('pipeline.models_loaded')

    def _run(self):
        logger.info(
            'pipeline.running',
            fps=self.config.inference_fps,
            batch_size=self.config.batch_size,
        )

        while self.running:
            loop_start = time.monotonic()

            frames = self._collect_frames()
            if not frames:
                time.sleep(self._frame_interval)
                continue

            active_frames = self.preprocessor.filter(frames)
            if not active_frames:
                time.sleep(self._frame_interval)
                continue

            batches = self._make_batches(active_frames)
            for batch in batches:
                detections = self.detectors.run(batch)
                tracked = self.trackers.update(detections)
                self.event_emitter.emit(tracked)

            elapsed = time.monotonic() - loop_start
            sleep_time = max(0, self._frame_interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)

    def _collect_frames(self):
        frames = []
        for cam_id, stream in self.streams.items():
            frame = stream.get_frame()
            if frame is not None:
                frames.append((cam_id, frame))
        return frames

    def _make_batches(self, frames):
        bs = self.config.batch_size
        return [frames[i:i + bs] for i in range(0, len(frames), bs)]


def main():
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt='iso'),
            structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(0),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )

    pipeline = PipelineManager()
    try:
        pipeline.start()
    except KeyboardInterrupt:
        pipeline.stop()


if __name__ == '__main__':
    main()
