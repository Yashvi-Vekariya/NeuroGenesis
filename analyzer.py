# analyzer.py
#Reads recent diary pages and says "needs work" if success rate is too low; can also group similar bad events.

from logger import JSONLogger
from sklearn.cluster import KMeans
import numpy as np

class SimpleAnalyzer:
    def __init__(self, logger: JSONLogger, window=200):
        self.logger = logger
        self.window = window

    def run(self):
        recs = self.logger.tail(self.window)
        if not recs:
            return {"need_improve": True, "success_rate": 0.0}
        # Fixed: Check if individual records were successful
        success_rate = sum(1 for r in recs if r.get("metrics", {}).get("success", False)) / max(1, len(recs))
        need = success_rate < 0.90
        return {"need_improve": need, "success_rate": success_rate}

    def cluster_failures(self, n_clusters=2):
        recs = self.logger.tail(self.window)
        X = []
        ids = []
        for r in recs:
            metric = r.get("metrics", {})
            if "success_rate" in metric:
                X.append([metric["success_rate"], metric.get("latency_p50", 0)])
                ids.append(r.get("id"))
        if len(X) < n_clusters:
            return []
        kmeans = KMeans(n_clusters=n_clusters, random_state=0, n_init=10).fit(np.array(X))
        clusters = {}
        for idx, label in enumerate(kmeans.labels_):
            clusters.setdefault(label, []).append(ids[idx])
        return clusters