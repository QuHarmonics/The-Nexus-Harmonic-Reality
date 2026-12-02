# The interface between the compiler (knows WHAT, not WHERE) and the traveler (can reach WHERE).
#
#   WHAT   content / type / invariant. The compiler side speaks only this. It is the same in every frame.
#   WHERE  address / slot / location in the reader's table. Frame-bound. The reader side speaks only this.
#   ROUTE  a computable map WHAT -> WHERE. Cost ~ length of the address (n steps).
#   SEARCH what you are left with when no route map is known. Cost ~ size of the space (2^n).
#   HOLE   a WHAT written down before its WHERE is read. The unit of conversation.
#
# Protocol, in order, never reordered:
#   1 declare : write the WHAT and the route map's predicted WHERE. Seal it (SHA-256 of the text).
#   2 link    : read the data. A missing value is UNLINKED. It never counts as a landing.
#   3 land    : compare predicted WHERE with where the data actually puts the feature.
#   4 control : how often does a random WHERE of the same size land as well? (can the check fail?)
#
# Ledger words:
#   STANDS    WHERE supplied by someone else (imported theorem, measured fact).
#   RUNS      route map computed WHERE before the data was linked, and the data landed there.
#   DEAD END  route map computed WHERE; the data is somewhere else. Report expected vs got.
#   OPEN      hole declared, no route map yet. The WHAT is written; the WHERE is not.
import hashlib, json, random, time

# Rule added 2026-10-15 (Kulik): there is no WHAT without a way home. A hole must name, at sealing,
# the readout it returns through. Declaration and landing are offset, never concurrent: the seal is
# pushed at declaration and popped at landing, like a return address. Holes sealed before this rule
# (the two in nuclear_closure_audit.py) carry their way home only in the script header, not the seal.
class Hole:
    def __init__(self, name, what, route_map, predicted_where, way_home=None):
        self.name, self.what, self.route_map = name, what, route_map
        self.predicted = sorted(predicted_where)
        self.way_home = way_home
        body = {"name": name, "what": what, "route": route_map, "where": self.predicted}
        if way_home is not None: body["way_home"] = way_home
        text = json.dumps(body, sort_keys=True)
        self.seal = hashlib.sha256(text.encode()).hexdigest()
        self.sealed_at = time.strftime("%Y-%m-%dT%H:%M:%S")
        self.text = text

    def land(self, score, universe, k=None, trials=200000, rng_seed=1):
        """score: dict WHERE -> feature strength from the linked data (UNLINKED slots absent).
        Landing = predicted slots occupy the top-k ranks of the score. Control = random k-sets."""
        k = k or len(self.predicted)
        linked = [w for w in self.predicted if w in score]
        unlinked = [w for w in self.predicted if w not in score]
        order = sorted(score, key=lambda w: -score[w])
        rank = {w: i + 1 for i, w in enumerate(order)}
        got_top = order[:k]
        hit = sorted(rank[w] for w in linked) == list(range(1, len(linked) + 1))
        # control: chance a random k-set from the universe has rank-sum <= observed
        obs = sum(rank[w] for w in linked)
        pool = [w for w in universe if w in score]
        rng = random.Random(rng_seed)
        as_good = sum(1 for _ in range(trials)
                      if sum(rank[w] for w in rng.sample(pool, len(linked))) <= obs)
        return {"ranks": {w: rank[w] for w in linked}, "unlinked": unlinked,
                "top_k_got": got_top, "landed": hit and not unlinked,
                "chance_as_good": as_good / trials, "pool": len(pool)}
