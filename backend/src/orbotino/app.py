import asyncio
import logging
import signal

from orbotino.core.bus import EventBus
from orbotino.core.settings import Settings
from orbotino.db.session import Database

logger = logging.getLogger(__name__)


class Application:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._stop_event = asyncio.Event()
        self.db = Database(self.settings.database_url)
        self.bus = EventBus()

    def request_stop(self) -> None:
        logger.info("Stop requested!")
        self._stop_event.set()

    async def start(self) -> None:
        logger.info("orbotino starting in %s mode", self.settings.orbotino_env)
        # startup code

    async def stop(self) -> None:
        logger.info("orbotino stopping")
        # shutdown code
        await self.bus.drain()
        await self.db.dispose()
        logger.info("orbotino stopped")

    def _install_signal_handlers(self) -> None:
        loop = asyncio.get_running_loop()
        try:
            for sig in (signal.SIGINT, signal.SIGTERM):
                loop.add_signal_handler(sig, self.request_stop)
        except NotImplementedError:
            # Windows: no loop signal handlers. asyncio.run() handles Ctrl+C by
            # cancelling the main task, so the finally block in run() still stops us.
            logger.debug("Signal handlers not supported on this platform")

    async def run(self, install_signal_handlers: bool = True) -> None:
        if install_signal_handlers:
            self._install_signal_handlers()

        try:
            await self.start()
            await self._stop_event.wait()
        finally:
            await self.stop()
