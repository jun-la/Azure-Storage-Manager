#!/usr/bin/env python3
"""
Example usage of Azure Storage Manager
Demonstrates various practical use cases for Azure Blob Storage operations.
"""

import os
import json
from datetime import datetime
from azure_storage_manager import AzureStorageManager


def example_basic_operations():
    """Demonstrate basic upload, download, and list operations."""
    print("=== Basic Operations Example ===")
    
    # Initialize storage manager (you'll need to set up your config)
    try:
        with open("azure_config.json", 'r') as f:
            config = json.load(f)
        
        storage_manager = AzureStorageManager(
            connection_string=config['connection_string'],
            container_name=config['container_name']
        )
        
        # Create a sample file
        sample_data = "This is sample data for testing Azure Storage operations."
        with open("test_file.txt", "w") as f:
            f.write(sample_data)
        
        # Upload file
        print("1. Uploading test file...")
        if storage_manager.upload_file("test_file.txt", "example/test_file.txt"):
            print("   ✓ File uploaded successfully")
        
        # List blobs
        print("\n2. Listing blobs...")
        blobs = storage_manager.list_blobs()
        for blob in blobs:
            print(f"   - {blob['name']} ({blob['size']} bytes)")
        
        # Download file
        print("\n3. Downloading file...")
        if storage_manager.download_file("example/test_file.txt", "downloaded_test_file.txt"):
            print("   ✓ File downloaded successfully")
        
        # Clean up
        for file in ["test_file.txt", "downloaded_test_file.txt"]:
            if os.path.exists(file):
                os.remove(file)
        
        print("\n   ✓ Basic operations completed successfully!")
        
    except FileNotFoundError:
        print("   ⚠ Configuration file not found. Please set up azure_config.json")
    except Exception as e:
        print(f"   ✗ Error: {str(e)}")


def example_text_operations():
    """Demonstrate text upload and download operations."""
    print("\n=== Text Operations Example ===")
    
    try:
        with open("azure_config.json", 'r') as f:
            config = json.load(f)
        
        storage_manager = AzureStorageManager(
            connection_string=config['connection_string'],
            container_name=config['container_name']
        )
        
        # Upload text directly
        print("1. Uploading text content...")
        sample_text = "Hello from Azure Storage!\nThis is a direct text upload."
        if storage_manager.upload_text(sample_text, "example/direct_text.txt"):
            print("   ✓ Text uploaded successfully")
        
        # Download and display text
        print("\n2. Downloading and displaying text...")
        downloaded_text = storage_manager.download_text("example/direct_text.txt")
        if downloaded_text:
            print(f"   Downloaded content:\n   '{downloaded_text}'")
        
        # Upload JSON data
        print("\n3. Uploading JSON data...")
        json_data = {
            "timestamp": datetime.now().isoformat(),
            "user": "example_user",
            "data": {"key1": "value1", "key2": "value2"}
        }
        if storage_manager.upload_text(json.dumps(json_data, indent=2), "example/data.json"):
            print("   ✓ JSON data uploaded successfully")
        
        print("\n   ✓ Text operations completed successfully!")
        
    except FileNotFoundError:
        print("   ⚠ Configuration file not found. Please set up azure_config.json")
    except Exception as e:
        print(f"   ✗ Error: {str(e)}")


def example_batch_operations():
    """Demonstrate batch file operations."""
    print("\n=== Batch Operations Example ===")
    
    try:
        with open("azure_config.json", 'r') as f:
            config = json.load(f)
        
        storage_manager = AzureStorageManager(
            connection_string=config['connection_string'],
            container_name=config['container_name']
        )
        
        # Create multiple test files
        print("1. Creating test files...")
        test_files = [
            ("file1.txt", "Content of file 1"),
            ("file2.txt", "Content of file 2"),
            ("file3.txt", "Content of file 3")
        ]
        
        for filename, content in test_files:
            with open(filename, "w") as f:
                f.write(content)
            print(f"   Created {filename}")
        
        # Upload all files
        print("\n2. Uploading all files...")
        for filename, _ in test_files:
            if storage_manager.upload_file(filename, f"batch/{filename}"):
                print(f"   ✓ Uploaded {filename}")
        
        # List files in batch directory
        print("\n3. Listing files in batch directory...")
        batch_files = storage_manager.list_blobs("batch/")
        for blob in batch_files:
            print(f"   - {blob['name']} ({blob['size']} bytes)")
        
        # Download all files
        print("\n4. Downloading all files...")
        for filename, _ in test_files:
            download_path = f"downloaded_{filename}"
            if storage_manager.download_file(f"batch/{filename}", download_path):
                print(f"   ✓ Downloaded {filename}")
        
        # Clean up
        print("\n5. Cleaning up local files...")
        for filename, _ in test_files:
            for file_path in [filename, f"downloaded_{filename}"]:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    print(f"   Removed {file_path}")
        
        print("\n   ✓ Batch operations completed successfully!")
        
    except FileNotFoundError:
        print("   ⚠ Configuration file not found. Please set up azure_config.json")
    except Exception as e:
        print(f"   ✗ Error: {str(e)}")


def example_backup_system():
    """Demonstrate a simple backup system."""
    print("\n=== Backup System Example ===")
    
    try:
        with open("azure_config.json", 'r') as f:
            config = json.load(f)
        
        storage_manager = AzureStorageManager(
            connection_string=config['connection_string'],
            container_name=config['container_name']
        )
        
        # Create backup data
        print("1. Creating backup data...")
        backup_data = {
            "backup_id": f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0",
            "files": [
                {"name": "config.json", "size": 1024},
                {"name": "data.csv", "size": 2048},
                {"name": "log.txt", "size": 512}
            ],
            "metadata": {
                "created_by": "backup_system",
                "description": "Example backup"
            }
        }
        
        # Upload backup manifest
        backup_filename = f"backups/{backup_data['backup_id']}.json"
        if storage_manager.upload_text(json.dumps(backup_data, indent=2), backup_filename):
            print(f"   ✓ Backup manifest uploaded: {backup_filename}")
        
        # List all backups
        print("\n2. Listing all backups...")
        backups = storage_manager.list_blobs("backups/")
        for backup in backups:
            print(f"   - {backup['name']} ({backup['size']} bytes)")
        
        # Download and restore latest backup
        if backups:
            latest_backup = max(backups, key=lambda x: x['last_modified'])
            print(f"\n3. Downloading latest backup: {latest_backup['name']}")
            
            backup_content = storage_manager.download_text(latest_backup['name'])
            if backup_content:
                restored_data = json.loads(backup_content)
                print(f"   ✓ Backup restored: {restored_data['backup_id']}")
                print(f"   Timestamp: {restored_data['timestamp']}")
                print(f"   Files: {len(restored_data['files'])}")
        
        print("\n   ✓ Backup system example completed successfully!")
        
    except FileNotFoundError:
        print("   ⚠ Configuration file not found. Please set up azure_config.json")
    except Exception as e:
        print(f"   ✗ Error: {str(e)}")


def main():
    """Run all example functions."""
    print("Azure Storage Manager - Example Usage")
    print("=" * 50)
    
    # Check if configuration exists
    if not os.path.exists("azure_config.json"):
        print("⚠ Configuration file 'azure_config.json' not found!")
        print("Please create it with your Azure Storage connection string.")
        print("Example:")
        print('{"connection_string": "DefaultEndpointsProtocol=https;AccountName=YOUR_ACCOUNT;AccountKey=YOUR_KEY;EndpointSuffix=core.windows.net", "container_name": "mycontainer"}')
        return
    
    # Run examples
    example_basic_operations()
    example_text_operations()
    example_batch_operations()
    example_backup_system()
    
    print("\n" + "=" * 50)
    print("All examples completed!")
    print("Check the Azure Portal to see your uploaded files.")


if __name__ == "__main__":
    main() 