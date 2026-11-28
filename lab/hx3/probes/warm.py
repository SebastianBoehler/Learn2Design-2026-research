"""HX3 campaign cache warm-up: compile the full engine and every low-fi grid (5, 10, 25) once per development
topology into the shared cache, then return. The result records first-call times and cache state."""


def search(ctx):
    z = ctx.to_z(ctx.resonate(ctx.transplant_all()[:64]))
    ctx.eval_z(z)
    ctx.log("full first", round(ctx.elapsed(), 1))
    for nf in (10, 5, 25):
        ctx.eval_z_lowfi(z, nf)
        ctx.log(f"lowfi{nf} first", round(ctx.elapsed(), 1))
