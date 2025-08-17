#!/usr/bin/env python3
"""
Azure Storage Manager
A Python program to read and write files to Azure Storage Blob Service.
"""

import os
import logging
from typing import Optional, List, Dict, Any
from azure.storage.blob import BlobServiceClient, BlobClient, ContainerClient
from azure.core.exceptions import ResourceExistsError, ResourceNotFoundError
import json
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AzureStorageManager:
    """Manages Azure Storage Blob operations."""
    
    def __init__(self, connection_string: str, container_name: str = "default"):
        """
        Initialize Azure Storage Manager.
        
        Args:
            connection_string: Azure Storage connection string
            container_name: Name of the blob container
        """
        self.connection_string = connection_string
        self.container_name = container_name
        self.blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        self.container_client = self.blob_service_client.get_container_client(container_name)
        
        # Ensure container exists
        self._ensure_container_exists()
    
    def _ensure_container_exists(self):
        """Ensure the container exists, create if it doesn't."""
        try:
            self.container_client.get_container_properties()
            logger.info(f"Container '{self.container_name}' already exists.")
        except ResourceNotFoundError:
            logger.info(f"Creating container '{self.container_name}'...")
            self.container_client.create_container()
            logger.info(f"Container '{self.container_name}' created successfully.")
    
    def upload_file(self, local_file_path: str, blob_name: Optional[str] = None) -> bool:
        """
        Upload a file to Azure Blob Storage.
        
        Args:
            local_file_path: Path to the local file
            blob_name: Name for the blob in Azure (defaults to filename)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not os.path.exists(local_file_path):
                logger.error(f"Local file not found: {local_file_path}")
                return False
            
            if blob_name is None:
                blob_name = os.path.basename(local_file_path)
            
            blob_client = self.container_client.get_blob_client(blob_name)
            
            with open(local_file_path, "rb") as data:
                blob_client.upload_blob(data, overwrite=True)
            
            logger.info(f"Successfully uploaded '{local_file_path}' as '{blob_name}'")
            return True
            
        except Exception as e:
            logger.error(f"Error uploading file: {str(e)}")
            return False
    
    def download_file(self, blob_name: str, local_file_path: str) -> bool:
        """
        Download a file from Azure Blob Storage.
        
        Args:
            blob_name: Name of the blob in Azure
            local_file_path: Path where to save the local file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            blob_client = self.container_client.get_blob_client(blob_name)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(local_file_path), exist_ok=True)
            
            with open(local_file_path, "wb") as download_file:
                download_stream = blob_client.download_blob()
                download_file.write(download_stream.readall())
            
            logger.info(f"Successfully downloaded '{blob_name}' to '{local_file_path}'")
            return True
            
        except ResourceNotFoundError:
            logger.error(f"Blob '{blob_name}' not found in container '{self.container_name}'")
            return False
        except Exception as e:
            logger.error(f"Error downloading file: {str(e)}")
            return False
    
    def list_blobs(self, name_starts_with: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List all blobs in the container.
        
        Args:
            name_starts_with: Filter blobs by name prefix
            
        Returns:
            List of blob information dictionaries
        """
        try:
            blobs = []
            blob_list = self.container_client.list_blobs(name_starts_with=name_starts_with)
            
            for blob in blob_list:
                blob_info = {
                    'name': blob.name,
                    'size': blob.size,
                    'last_modified': blob.last_modified,
                    'content_type': blob.content_settings.content_type,
                    'etag': blob.etag
                }
                blobs.append(blob_info)
            
            logger.info(f"Found {len(blobs)} blobs in container '{self.container_name}'")
            return blobs
            
        except Exception as e:
            logger.error(f"Error listing blobs: {str(e)}")
            return []
    
    def delete_blob(self, blob_name: str) -> bool:
        """
        Delete a blob from Azure Storage.
        
        Args:
            blob_name: Name of the blob to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            blob_client = self.container_client.get_blob_client(blob_name)
            blob_client.delete_blob()
            
            logger.info(f"Successfully deleted blob '{blob_name}'")
            return True
            
        except ResourceNotFoundError:
            logger.error(f"Blob '{blob_name}' not found")
            return False
        except Exception as e:
            logger.error(f"Error deleting blob: {str(e)}")
            return False
    
    def upload_text(self, text: str, blob_name: str) -> bool:
        """
        Upload text content directly to Azure Blob Storage.
        
        Args:
            text: Text content to upload
            blob_name: Name for the blob in Azure
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            blob_client = self.container_client.get_blob_client(blob_name)
            blob_client.upload_blob(text, overwrite=True)
            
            logger.info(f"Successfully uploaded text as '{blob_name}'")
            return True
            
        except Exception as e:
            logger.error(f"Error uploading text: {str(e)}")
            return False
    
    def download_text(self, blob_name: str) -> Optional[str]:
        """
        Download text content from Azure Blob Storage.
        
        Args:
            blob_name: Name of the blob in Azure
            
        Returns:
            str: Text content if successful, None otherwise
        """
        try:
            blob_client = self.container_client.get_blob_client(blob_name)
            download_stream = blob_client.download_blob()
            content = download_stream.readall().decode('utf-8')
            
            logger.info(f"Successfully downloaded text from '{blob_name}'")
            return content
            
        except ResourceNotFoundError:
            logger.error(f"Blob '{blob_name}' not found")
            return None
        except Exception as e:
            logger.error(f"Error downloading text: {str(e)}")
            return None
    
    def get_blob_url(self, blob_name: str) -> Optional[str]:
        """
        Get the URL for a blob.
        
        Args:
            blob_name: Name of the blob
            
        Returns:
            str: Blob URL if successful, None otherwise
        """
        try:
            blob_client = self.container_client.get_blob_client(blob_name)
            return blob_client.url
        except Exception as e:
            logger.error(f"Error getting blob URL: {str(e)}")
            return None


def main():
    """Example usage of Azure Storage Manager."""
    
    # Load configuration
    config_file = "azure_config.json"
    
    if not os.path.exists(config_file):
        print(f"Configuration file '{config_file}' not found.")
        print("Please create it with your Azure Storage connection string.")
        return
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        
#        connection_string = config.get('connection_string')
        container_name = config.get('container_name', 'mycontainer')
        
#        if not connection_string:
#            print("Connection string not found in configuration file.")
#            return
        
    except Exception as e:
        print(f"Error reading configuration: {str(e)}")
        return
    
    connection_string = os.getenv('AZURE_STORAGE_CONNECTION_STRING')

    if not connection_string:
        print("Connection string not found in environment variables.")
        return


    # Initialize storage manager
    storage_manager = AzureStorageManager(connection_string, container_name)
    
    # Example operations
    print("=== Azure Storage Manager Demo ===\n")
    
    # 1. Upload a text file
    print("1. Uploading a sample text file...")
    sample_text = "Hello from Azure Storage!\nThis is a sample file uploaded via Python."
    with open("sample.txt", "w") as f:
        f.write(sample_text)
    
    if storage_manager.upload_file("sample.txt", "sample.txt"):
        print("✓ Sample file uploaded successfully")
    
    # 2. Upload text directly
    print("\n2. Uploading text directly...")
    if storage_manager.upload_text("Direct text upload test", "direct_text.txt"):
        print("✓ Text uploaded successfully")
    
    # 3. List all blobs
    print("\n3. Listing all blobs in container...")
    blobs = storage_manager.list_blobs()
    for blob in blobs:
        print(f"  - {blob['name']} ({blob['size']} bytes)")
    
    # 4. Download and display text
    print("\n4. Downloading and displaying text content...")
    content = storage_manager.download_text("direct_text.txt")
    if content:
        print(f"  Downloaded content: '{content}'")
    
    # 5. Get blob URL
    print("\n5. Getting blob URL...")
    url = storage_manager.get_blob_url("sample.txt")
    if url:
        print(f"  Blob URL: {url}")
    
    # 6. Download file
    print("\n6. Downloading file...")
    if storage_manager.download_file("sample.txt", "downloaded_sample.txt"):
        print("✓ File downloaded successfully")
    
    # Clean up local files
    print("\n7. Cleaning up local files...")
    for file in ["sample.txt", "downloaded_sample.txt"]:
        if os.path.exists(file):
            os.remove(file)
            print(f"  Removed {file}")
    
    print("\n=== Demo completed successfully! ===")


if __name__ == "__main__":
    main() 