"""HX3 check B follow-up: which JAX cache-key component differs between nodes? Prints per-component hashes of the
persistent-cache key for one fixed jitted function, plus the serialized accelerator topology digest."""
import hashlib
import logging
import socket
import sys

import jax
import jax.numpy as jnp
import numpy as np

logging.basicConfig(stream=sys.stdout, level=logging.WARNING, format="%(message)s")
logging.getLogger("jax._src.cache_key").setLevel(logging.DEBUG)
jax.config.update("jax_compilation_cache_dir", sys.argv[1])
jax.config.update("jax_persistent_cache_min_compile_time_secs", 0.0)
jax.config.update("jax_persistent_cache_min_entry_size_bytes", 0)
from jax._src.lib import xla_client  # noqa: E402
from jax._src import cache_key as CK  # noqa: E402

_orig = CK._hash_serialized_compile_options


def _dump(hash_obj, opts, *a, **k):  # also write the serialized options (after JAX's own clearing) for a diff
    import copy, os
    h = hashlib.sha256()
    _orig(h, opts, *a, **k)
    raw = copy.deepcopy(opts)
    if len(sys.argv) > 2:
        with open(os.path.join(sys.argv[2], socket.gethostname() + ".bin"), "wb") as fh:
            fh.write(raw.SerializeAsString())
    return _orig(hash_obj, opts, *a, **k)


CK._hash_serialized_compile_options = _dump

devs = jax.devices()
topo = xla_client.get_topology_for_devices(devs[:1]).serialize()
print("host", socket.gethostname(), "platform_version", devs[0].client.platform_version)
print("topology_sha", hashlib.sha256(topo).hexdigest()[:16], "len", len(topo))
f = jax.jit(lambda x: jnp.sin(x) @ x)
f(jnp.asarray(np.ones((64, 64)))).block_until_ready()
