"""Local route feedback; observed costs are caller-supplied, not trusted telemetry."""
from sdk.rkl_audit import audit_path

class RouteFeedback:
    def __init__(self, network):
        self.network = network
        self.seen = set()

    def observe(self, start, end, encoded, costs, *, authorize):
        nodes, _, path = self.network.route(start,end)
        costs = tuple(costs)
        if len(costs) != len(nodes)-1 or any(type(c) is not int or not 1 <= c <= 1000000 for c in costs):
            raise ValueError("invalid cost evidence")
        receipt = audit_path(path,encoded)
        key = (nodes,receipt["sha256"])
        if authorize(nodes,receipt,costs) is not True:
            raise ValueError("feedback not authorized")
        if key in self.seen:
            return False
        if len(self.seen) >= 4096:
            raise ValueError("feedback capacity exhausted")
        for a,b,c in zip(nodes,nodes[1:],costs):
            old = self.network.edges[a][b]
            self.network.edges[a][b] = (old+c+1)//2
        self.seen.add(key)
        return True
