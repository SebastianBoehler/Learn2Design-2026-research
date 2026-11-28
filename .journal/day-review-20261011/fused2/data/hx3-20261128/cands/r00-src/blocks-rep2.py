def search(ctx):
    B = ctx.blocks
    pool = B.pool(B.starts())
    B.descend(pool, until=0.30, max_steps=30); B.cut(pool, 192)
    B.descend(pool, until=0.38, max_steps=60); B.cut(pool, 64)
    pool.full[:] = 1e9; B.step(pool, nfreq=None)
    B.descend(pool, until=1.0, full_every=24, refresh_s=100)
