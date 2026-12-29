"""The label of the running build (G-V4 T-LIVE-01, D-750): `dev+<commit>` for the living MVP, the tag for a release.
deploy/build.sh and deploy/deploy-current.sh pass it into the image at build time (MIA_VERSION); a checkout run without it says so."""
import os

UNVERSIONED = "unversioned"


def label():
    return os.environ.get("MIA_VERSION") or UNVERSIONED
