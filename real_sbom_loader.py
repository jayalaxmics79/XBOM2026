import os
import pandas as pd
import requests
import json
from typing import Dict, List, Tuple
import numpy as np
from datetime import datetime, timezone
import networkx as nx
from tqdm import tqdm

class RealSBOMLoader:
    """Loader for real-world SBOM data from Libraries.io and OSV."""
    
    def __init__(self, cache_dir: str = "data_cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        
        # Libraries.io API base URL (you'll need an API key)
        self.libraries_io_base = "https://libraries.io/api"
        self.osv_base = "https://api.osv.dev/v1"
        
        # Cache for dependency graphs
        self.dep_graphs: Dict[str, nx.DiGraph] = {}
        
    def set_api_key(self, api_key: str):
        """Set Libraries.io API key."""
        self.api_key = api_key
        
    def fetch_package_data(self, ecosystem: str, package_name: str) -> Dict:
        """Fetch package metadata from Libraries.io."""
        cache_file = os.path.join(self.cache_dir, f"{ecosystem}_{package_name.replace('/', '_')}.json")
        
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        url = f"{self.libraries_io_base}/{ecosystem}/{package_name}"
        params = {'api_key': self.api_key}
        
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            with open(cache_file, 'w') as f:
                json.dump(data, f)
            return data
        else:
            raise Exception(f"Failed to fetch package data: {response.status_code}")
            
    def fetch_vulnerabilities(self, package: str, ecosystem: str) -> List[Dict]:
        """Fetch vulnerability data from OSV."""
        cache_file = os.path.join(self.cache_dir, f"vuln_{ecosystem}_{package.replace('/', '_')}.json")
        
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        query = {
            "package": {
                "name": package,
                "ecosystem": ecosystem
            }
        }
        
        response = requests.post(f"{self.osv_base}/query", json=query)
        if response.status_code == 200:
            data = response.json().get('vulns', [])
            with open(cache_file, 'w') as f:
                json.dump(data, f)
            return data
        else:
            raise Exception(f"Failed to fetch vulnerability data: {response.status_code}")
    
    def build_dependency_graph(self, ecosystem: str, package_name: str, max_depth: int = 2) -> nx.DiGraph:
        """Build dependency graph for a package."""
        if f"{ecosystem}/{package_name}" in self.dep_graphs:
            return self.dep_graphs[f"{ecosystem}/{package_name}"]
            
        G = nx.DiGraph()
        visited = set()
        
        def add_deps(pkg: str, depth: int):
            if depth > max_depth or pkg in visited:
                return
            visited.add(pkg)
            
            try:
                data = self.fetch_package_data(ecosystem, pkg)
                deps = data.get('dependencies', [])
                
                for dep in deps:
                    dep_name = dep.get('name')
                    if dep_name:
                        G.add_edge(pkg, dep_name)
                        add_deps(dep_name, depth + 1)
            except Exception as e:
                print(f"Error fetching deps for {pkg}: {e}")
                
        add_deps(package_name, 0)
        self.dep_graphs[f"{ecosystem}/{package_name}"] = G
        return G
        
    def compute_graph_features(self, G: nx.DiGraph) -> Dict[str, float]:
        """Compute graph centrality features for nodes."""
        features = {}
        
        # Basic centrality measures
        features['in_degree'] = dict(G.in_degree())
        features['out_degree'] = dict(G.out_degree())
        
        try:
            features['pagerank'] = nx.pagerank(G)
        except:
            features['pagerank'] = {node: 0.0 for node in G.nodes()}
            
        try:
            features['betweenness'] = nx.betweenness_centrality(G)
        except:
            features['betweenness'] = {node: 0.0 for node in G.nodes()}
            
        return features
        
    def get_vulnerability_features(self, vulns: List[Dict]) -> Tuple[int, float]:
        """Extract vulnerability counts and severity scores."""
        if not vulns:
            return 0, 0.0
            
        count = len(vulns)
        severity_sum = 0.0
        
        for vuln in vulns:
            # Try to get CVSS score if available
            if 'severity' in vuln:
                try:
                    severity_sum += float(vuln['severity'][0]['score'])
                except:
                    severity_sum += 5.0  # default mid-range severity
                    
        return count, (severity_sum / count if count > 0 else 0.0)
        
    def load_ecosystem_packages(self, ecosystem: str, n_packages: int = 100) -> pd.DataFrame:
        """Load real SBOM data for multiple packages in an ecosystem."""
        rows = []
        
        # Fetch popular packages from Libraries.io
        url = f"{self.libraries_io_base}/search"
        params = {
            'platforms': ecosystem,
            'sort': 'rank',
            'per_page': n_packages,
            'api_key': self.api_key
        }
        
        response = requests.get(url, params=params)
        if response.status_code != 200:
            raise Exception(f"Failed to fetch package list: {response.status_code}")
            
        packages = response.json()
        
        for pkg in tqdm(packages, desc=f"Loading {ecosystem} packages"):
            try:
                name = pkg['name']
                
                # Build dependency graph
                G = self.build_dependency_graph(ecosystem, name)
                graph_features = self.compute_graph_features(G)
                
                # Get vulnerability data
                vulns = self.fetch_vulnerabilities(name, ecosystem)
                vuln_count, severity_score = self.get_vulnerability_features(vulns)
                
                # Basic features
                row = {
                    'component_name': name,
                    'ecosystem': ecosystem,
                    'num_direct_deps': len(pkg.get('dependencies', [])),
                    'num_transitive_deps': G.number_of_nodes() - 1,
                    'unique_licenses': len(set(pkg.get('licenses', []))),
                    'version_age_days': (datetime.now(timezone.utc) - datetime.fromisoformat(pkg['latest_release_published_at'])).days if pkg.get('latest_release_published_at') else 0,
                    'vulnerability_count': vuln_count,
                    'vulnerability_score': severity_score,
                    'is_dev_dependency': 0,  # Default to runtime dep
                    
                    # Graph features
                    'pagerank': graph_features['pagerank'].get(name, 0.0),
                    'betweenness': graph_features['betweenness'].get(name, 0.0),
                    'in_degree': graph_features['in_degree'].get(name, 0),
                    'out_degree': graph_features['out_degree'].get(name, 0),
                    
                    # Label severe cases as anomalies
                    'true_label': 1 if (vuln_count > 2 or severity_score > 7.0) else 0
                }
                
                rows.append(row)
                
            except Exception as e:
                print(f"Error processing {name}: {e}")
                continue
                
        df = pd.DataFrame(rows)
        return df

if __name__ == "__main__":
    # Example usage
    loader = RealSBOMLoader(cache_dir="sbom_data_cache")
    
    # You need to set your Libraries.io API key
    # Get one from: https://libraries.io/api
    # loader.set_api_key("your-api-key-here")
    
    # Load PyPI packages as example
    try:
        df = loader.load_ecosystem_packages('pypi', n_packages=50)
        print("\nLoaded PyPI packages:")
        print(df.head())
        print("\nShape:", df.shape)
        print("\nFeature statistics:")
        print(df.describe())
        
        # Save to both CSV and Parquet
        df.to_csv('real_sbom_data.csv', index=False)
        df.to_parquet('real_sbom_data.parquet', index=False)
        print("\nData saved to real_sbom_data.csv and real_sbom_data.parquet")
        
    except Exception as e:
        print(f"Error in main: {e}")