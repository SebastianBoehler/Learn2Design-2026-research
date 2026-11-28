def search(ctx):
    B = ctx.blocks
    pool = B.pool(B.starts(n_fresh=256))
    B.race(pool, until=0.40)
    B.rerank_full(pool, keep=64)
    B.refine(pool, until=1.0)
