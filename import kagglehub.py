import kagglehub

# Download latest version
path = kagglehub.dataset_download("francescomanzoni/vulnerability-management-datasets")

print("Path to dataset files:", path)