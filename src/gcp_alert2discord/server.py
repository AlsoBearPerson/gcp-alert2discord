"""Entrypoint script for running as a serverless container.

This file is basically the equivalent of running
> gunicorn -worker_class asgi gcp_alert2discord.app:app
but having it in python means less jumping between scripting languages,
and gunicorn would eventually run python anyway.
"""

import typing

from gunicorn.app import base

# Not using "from ." for the benefit of making this script runnable directly,
# though that still requires proper project sync, or running from src/.
# Typical invocation happens via [project.scripts] in pyproject.toml,
# which imports us as a normal package.
from gcp_alert2discord import app


class Application(base.BaseApplication):
    """Adapt to how gunicorn wants to be held by a caller.

    Things are a bit convoluted here since the expected use case is for a web
    framework that wants to embed gunicorn as a convenient bundled-server feature,
    while we're just an application wanting to serve itself.

    On the upside, we get to sidestep some of the weirder details of how
    applications are loaded and configs applied.
    """
    @typing.override
    def load(self):
        return app.app()

    @typing.override
    def load_config(self):
        """Apply our hardcoded config, in lieu of a config file.

        Normally this is where you'd be expected to handle commandline options
        and various configuration files, but we don't bother:
        We're expecting to run as a hermetic container, so we don't really
        need or even want a lot of at-runtime configurability:
        To alter configuration, people should just rebuild the container.
        """
        # As we're a starlette app, enable ASGI mode.
        self.cfg.set('worker_class', 'asgi')
        # Might as well omit the control socket, not much point on a container
        # running in an environment without ssh access.
        self.cfg.set('control_socket_disable', True)
        # Disabling worker timeout silences some log noise, since under
        # "CPU allocated only during requests" the container is essentially
        # frozen out of CPU for minutes at a time, which then triggers gunicorn
        # to kill what it sees as a stuck worker.
        self.cfg.set('timeout', 0)
        # We don't override 'bind' as the default behavior suits us fine,
        # even if it is a bit surprising: It defaults to 127.0.0.1:8000,
        # except if the PORT environment variable is set, then it instead
        # istens on 0.0.0.0:$PORT - which is exactly what we want, and
        # GCP Run helpfully sets that variable for us.
        # We also don't change the worker count or thread count,
        # we're not going to see huge concurrency.


def main():
    """This function runs as PID 1 in the container."""
    # Beware of doing significant things here: gunicorn uses os.fork()
    # to boot worker processes, so background threads may behave oddly.
    Application().run()


if __name__ == '__main__':
    main()
