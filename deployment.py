from azure.ai.ml import MLClient
from azure.identity import DefaultAzureCredential
from azure.ai.ml.entities import (
    ManagedOnlineEndpoint,
    ManagedOnlineDeployment,
    Model,
    Environment,
    CodeConfiguration
)
import os
from dotenv import load_dotenv
import time

load_dotenv()

# Authenticating with the Azure ML service
subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
resource_group = os.getenv("AZURE_RESOURCE_GROUP")
workspace = os.getenv("AZURE_WORKSPACE")

ml_client = MLClient(
    DefaultAzureCredential(), subscription_id, resource_group, workspace
)

# Use a unique endpoint name with timestamp
endpoint_name = f"endpoint-test-{int(time.time())}"
print(f"Creating endpoint: {endpoint_name}")

# Try to delete any existing failed endpoint first
try:
    existing_endpoints = ml_client.online_endpoints.list()
    for ep in existing_endpoints:
        if ep.name.startswith("endpoint-test"):
            print(f"Found existing endpoint: {ep.name}, deleting...")
            ml_client.online_endpoints.begin_delete(name=ep.name).result()
            print(f"Deleted: {ep.name}")
except Exception as e:
    print(f"No existing endpoints to clean up: {e}")

# Defining the endpoint 
endpoint = ManagedOnlineEndpoint(
    name=endpoint_name,
    description="Endpoint for the smolnet model",
    auth_mode="key",
)

print("Creating endpoint...")
endpoint_poller = ml_client.online_endpoints.begin_create_or_update(endpoint)
endpoint_result = endpoint_poller.result()
print(f"Endpoint created: {endpoint_result.name}")

# Configure the deployment
model = Model(path="./model/model.pkl")
env = Environment(
    conda_file="./model/conda.yaml",
    image="mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu20.04:latest",
)

# Configure the deployment
blue_deployment = ManagedOnlineDeployment(
    name="blue",
    endpoint_name=endpoint_name,
    model=model,
    environment=env,
    code_configuration=CodeConfiguration(
        code="./scoring", scoring_script="score.py"
    ),
    instance_type="Standard_DS3_v2",
    instance_count=1,
)

print("Creating deployment...")
deployment_poller = ml_client.online_deployments.begin_create_or_update(blue_deployment)
deployment_result = deployment_poller.result()
print(f"Deployment created: {deployment_result.name}")

# Set traffic to 100% for the blue deployment
endpoint.traffic = {"blue": 100}
ml_client.online_endpoints.begin_create_or_update(endpoint).result()
print("Traffic set to 100% for blue deployment")

print(f"Endpoint URL: {endpoint_result.scoring_uri}")
