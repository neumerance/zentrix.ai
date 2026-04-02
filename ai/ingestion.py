import threading
import time
from typing import Optional

import av
import numpy as np
import structlog

logger = structlog.get_logger()

# Reconnection backoff: start at 1s, max out at 30s
_BACKOFF_BASE = 1.0
_BACKOFF_MAX = 30.0


class StreamIngestion:
    def __init__(self, camera_id: int, name: str, rtsp_url: str, fps: int):
        self.camera_id = camera_id
        self.name = name
        self.rtsp_url = rtsp_url
        self.fps = fps

        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._lock = threading.Lock()
        self._latest_frame: Optional[np.ndarray] = None

    def start(self):
        self._running = True
        self._thread = threading.Thread(
            target=self._ingest_loop,
            name=f'stream-{self.camera_id}',
            daemon=True,
        )
        self._thread.start()
        logger.info('ingestion.started', camera_id=self.camera_id, name=self.name)

    def stop(self):
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5.0)
        logger.info('ingestion.stopped', camera_id=self.camera_id)

    def get_frame(self) -> Optional[np.ndarray]:
        with self._lock:
            frame = self._latest_frame
            self._latest_frame = None
            return frame

    def _ingest_loop(self):
        backoff = _BACKOFF_BASE

        while self._running:
            try:
                self._read_stream()
                backoff = _BACKOFF_BASE
            except av.error.ExitError:
                if not self._running:
                    break
                logger.warning(
                    'ingestion.stream_exit',
                    camera_id=self.camera_id,
                    backoff=backoff,
                )
            except Exception:
                logger.exception(
                    'ingestion.stream_error',
                    camera_id=self.camera_id,
                    backoff=backoff,
                )

            if not self._running:
                break

            time.sleep(backoff)
            backoff = min(backoff * 2, _BACKOFF_MAX)

    def _read_stream(self):
        options = {
            'rtsp_transport': 'tcp',
            'stimeout': '5000000',
        }
        container = av.open(self.rtsp_url, options=options, timeout=10.0)

        try:
            stream = container.streams.video[0]
            stream.thread_type = 'AUTO'

            logger.info(
                'ingestion.connected',
                camera_id=self.camera_id,
                codec=stream.codec_context.name,
                resolution=f'{stream.width}x{stream.height}',
            )

            for frame in container.decode(video=0):
                if not self._running:
                    break

                ndarray = frame.to_ndarray(format='bgr24')

                with self._lock:
                    self._latest_frame = ndarray
        finally:
            container.close()
