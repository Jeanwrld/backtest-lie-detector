import examples
from leakcheck import check

df = examples.random_walk(200)
assert not check(df, examples.momentum)[0].leaked.any()
for fn in (examples.centered_average, examples.full_sample_zscore, examples.tomorrow_peek):
    assert check(df, fn)[0].leaked.any(), fn.__name__
print("all passed")
