"""Composition root for OpenCastKits."""
from .runtime import Runtime


def create_application(services):
    return Runtime(services)


def main():
    from . import composition
    create_application(composition).run()
