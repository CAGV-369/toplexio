import random
def shuffle_q(q, seed):
    rng = random.Random(seed)
    order = list(range(4)); rng.shuffle(order)
    q["options"] = [q["options"][i] for i in order]
    q["answer"] = order.index(q["answer"])
    return q
