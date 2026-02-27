import pandas as pd

def load_sbom_data(filepath):
    df = pd.read_csv(filepath)
    return df

if __name__ == "__main__":
    df = load_sbom_data("sbom_sample.csv")
    print(df.head())
