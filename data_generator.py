import pandas as pd
import numpy as np


def generate_synthetic_sbom(n=10000, anomaly_fraction=0.01, seed=42):
    rng = np.random.default_rng(seed)
    names = [f"component_{i}" for i in range(n)]

    num_direct = rng.poisson(5, size=n) + 1
    num_trans = (num_direct * rng.poisson(3, size=n)).clip(0)
    unique_licenses = rng.integers(1, 4, size=n)
    version_age = rng.exponential(scale=365, size=n).astype(int)
    binary_size = rng.lognormal(mean=7, sigma=1.0, size=n).astype(int)
    vuln_score = np.clip(rng.normal(loc=0.1, scale=0.3, size=n), 0, None)
    is_dev = rng.binomial(1, 0.2, size=n)

    df = pd.DataFrame({
        'component_name': names,
        'num_direct_deps': num_direct,
        'num_transitive_deps': num_trans,
        'unique_licenses': unique_licenses,
        'version_age_days': version_age,
        'binary_size_kb': binary_size,
        'vulnerability_score': vuln_score,
        'is_dev_dependency': is_dev,
    })

    # Synthesize a lightweight dependency graph and compute graph features
    # We'll use a directed graph where edges go from component -> dependency
    try:
        import networkx as nx
        G = nx.DiGraph()
        G.add_nodes_from(df['component_name'].tolist())
        rng = np.random.default_rng(seed + 1)
        for i, name in enumerate(df['component_name']):
            k = min(int(df.at[i, 'num_direct_deps']), 10)
            if k <= 0:
                continue
            choices = rng.choice(df['component_name'].values, size=k, replace=False)
            for c in choices:
                if c != name:
                    G.add_edge(name, c)

        try:
            pagerank = nx.pagerank(G)
        except Exception:
            pagerank = {n: 0.0 for n in G.nodes()}

        try:
            betweenness = nx.betweenness_centrality(G)
        except Exception:
            betweenness = {n: 0.0 for n in G.nodes()}

        in_deg = dict(G.in_degree())
        out_deg = dict(G.out_degree())

        df['pagerank'] = df['component_name'].map(lambda n: pagerank.get(n, 0.0))
        df['betweenness'] = df['component_name'].map(lambda n: betweenness.get(n, 0.0))
        df['in_degree'] = df['component_name'].map(lambda n: in_deg.get(n, 0))
        df['out_degree'] = df['component_name'].map(lambda n: out_deg.get(n, 0))
    except Exception:
        df['pagerank'] = 0.0
        df['betweenness'] = 0.0
        df['in_degree'] = 0
        df['out_degree'] = 0

    k = max(1, int(n * anomaly_fraction))
    anomaly_idx = rng.choice(n, size=k, replace=False)
    df.loc[anomaly_idx, 'num_direct_deps'] = df.loc[anomaly_idx, 'num_direct_deps'] * rng.integers(10, 50, size=k)
    df.loc[anomaly_idx, 'num_transitive_deps'] = df.loc[anomaly_idx, 'num_transitive_deps'] * rng.integers(20, 100, size=k)
    df.loc[anomaly_idx, 'vulnerability_score'] = df.loc[anomaly_idx, 'vulnerability_score'] + rng.uniform(3, 10, size=k)
    df.loc[anomaly_idx, 'binary_size_kb'] = df.loc[anomaly_idx, 'binary_size_kb'] * rng.integers(5, 50, size=k)
    df['true_label'] = 0
    df.loc[anomaly_idx, 'true_label'] = 1

    return df


if __name__ == '__main__':
    print("Generating small synthetic SBOM with 5000 rows for quick tests...")
    df = generate_synthetic_sbom(n=5000, anomaly_fraction=0.02)
    df.to_csv('synthetic_sbom.csv', index=False)
    print("Saved synthetic_sbom.csv")
