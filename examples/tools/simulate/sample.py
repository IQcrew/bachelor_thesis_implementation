"""Choose the simulated changes that go into one training set."""
import random


def pick(pool: list[dict], train_commits, n_real: int, share: float, seed: int = 1) -> list[dict]:
    """So many changes that they are `share` of real + simulated, if the pool has enough.

    Only changes made from a commit in `train_commits` are used: one made from a later
    commit would tell the model about code it has not seen yet.
    """
    if not 0 <= share < 1:
        raise ValueError(f"share must be at least 0 and below 1, not {share}")
    allowed = set(train_commits)
    eligible = [e for e in pool if e["simulated"]["source_commit"] in allowed]
    wanted = min(round(share * n_real / (1 - share)), len(eligible))
    chosen = set(random.Random(seed).sample(range(len(eligible)), wanted))
    return [e for i, e in enumerate(eligible) if i in chosen]
