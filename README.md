# Azure Storage Manager

A Python program to read and write files to Azure Storage Blob Service. This tool provides a comprehensive interface for managing files in Azure Blob Storage with features like upload, download, listing, and deletion.

## Features

- **File Upload**: Upload local files to Azure Blob Storage
- **File Download**: Download blobs from Azure Storage to local filesystem
- **Text Upload/Download**: Direct text content upload and download
- **Blob Listing**: List all blobs in a container with metadata
- **Blob Deletion**: Delete blobs from Azure Storage
- **URL Generation**: Get direct URLs for blobs
- **Container Management**: Automatic container creation
- **Error Handling**: Comprehensive error handling and logging

## Prerequisites

- Python 3.7 or higher
- Azure Storage Account
- Azure Storage Connection String

## Installation

1. **Clone or download this project**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Azure Storage**:
   - Edit `azure_config.json` with your Azure Storage connection string
   - Replace `YOUR_ACCOUNT_NAME` and `YOUR_ACCOUNT_KEY` with your actual values

## Getting Your Azure Storage Connection String

1. Go to the [Azure Portal](https://portal.azure.com)
2. Navigate to your Storage Account
3. Go to "Access keys" under "Security + networking"
4. Copy the connection string from either key1 or key2

## Usage

### Basic Usage

Run the demo program:
```bash
python azure_storage_manager.py
```

### Programmatic Usage

```python
from azure_storage_manager import AzureStorageManager

# Initialize the storage manager
storage_manager = AzureStorageManager(
    connection_string="your_connection_string",
    container_name="mycontainer"
)

# Upload a file
storage_manager.upload_file("local_file.txt", "remote_file.txt")

# Download a file
storage_manager.download_file("remote_file.txt", "downloaded_file.txt")

# Upload text directly
storage_manager.upload_text("Hello Azure Storage!", "message.txt")

# Download text content
content = storage_manager.download_text("message.txt")

# List all blobs
blobs = storage_manager.list_blobs()
for blob in blobs:
    print(f"Name: {blob['name']}, Size: {blob['size']} bytes")

# Delete a blob
storage_manager.delete_blob("message.txt")

# Get blob URL
url = storage_manager.get_blob_url("remote_file.txt")
```

## API Reference

### AzureStorageManager Class

#### Constructor
```python
AzureStorageManager(connection_string: str, container_name: str = "default")
```

#### Methods

- **`upload_file(local_file_path: str, blob_name: Optional[str] = None) -> bool`**
  - Upload a local file to Azure Blob Storage
  - Returns `True` if successful, `False` otherwise

- **`download_file(blob_name: str, local_file_path: str) -> bool`**
  - Download a blob from Azure Storage to local filesystem
  - Returns `True` if successful, `False` otherwise

- **`upload_text(text: str, blob_name: str) -> bool`**
  - Upload text content directly to Azure Blob Storage
  - Returns `True` if successful, `False` otherwise

- **`download_text(blob_name: str) -> Optional[str]`**
  - Download text content from Azure Blob Storage
  - Returns the text content if successful, `None` otherwise

- **`list_blobs(name_starts_with: Optional[str] = None) -> List[Dict[str, Any]]`**
  - List all blobs in the container
  - Optional filter by name prefix
  - Returns list of blob information dictionaries

- **`delete_blob(blob_name: str) -> bool`**
  - Delete a blob from Azure Storage
  - Returns `True` if successful, `False` otherwise

- **`get_blob_url(blob_name: str) -> Optional[str]`**
  - Get the URL for a blob
  - Returns the blob URL if successful, `None` otherwise

## Configuration

The `azure_config.json` file contains your Azure Storage configuration:

```json
{
    "connection_string": "DefaultEndpointsProtocol=https;AccountName=YOUR_ACCOUNT_NAME;AccountKey=YOUR_ACCOUNT_KEY;EndpointSuffix=core.windows.net",
    "container_name": "mycontainer"
}
```

## Security Best Practices

1. **Never commit your connection string to version control**
2. **Use environment variables for production deployments**
3. **Use Azure Key Vault for storing sensitive credentials**
4. **Implement proper access controls on your storage account**

## Error Handling

The program includes comprehensive error handling for:
- Invalid connection strings
- Network connectivity issues
- Missing files or blobs
- Permission errors
- Container creation failures

All errors are logged with appropriate messages and the program continues execution where possible.

## Examples

### Example 1: Batch File Upload
```python
import os
from azure_storage_manager import AzureStorageManager

storage_manager = AzureStorageManager("your_connection_string", "documents")

# Upload all files in a directory
directory = "local_files"
for filename in os.listdir(directory):
    file_path = os.path.join(directory, filename)
    if os.path.isfile(file_path):
        storage_manager.upload_file(file_path, f"documents/{filename}")
```

### Example 2: Data Backup
```python
from azure_storage_manager import AzureStorageManager
import json
from datetime import datetime

storage_manager = AzureStorageManager("your_connection_string", "backups")

# Create backup data
backup_data = {
    "timestamp": datetime.now().isoformat(),
    "data": {"key": "value"}
}

# Upload as JSON
storage_manager.upload_text(
    json.dumps(backup_data, indent=2),
    f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
)
```

### Example 3: File Synchronization
```python
from azure_storage_manager import AzureStorageManager
import os

storage_manager = AzureStorageManager("your_connection_string", "sync")

# List remote files
remote_files = {blob['name']: blob['last_modified'] for blob in storage_manager.list_blobs()}

# Check local files and upload if newer
local_directory = "local_sync"
for filename in os.listdir(local_directory):
    local_path = os.path.join(local_directory, filename)
    if os.path.isfile(local_path):
        local_mtime = os.path.getmtime(local_path)
        
        if filename not in remote_files or local_mtime > remote_files[filename].timestamp():
            storage_manager.upload_file(local_path, filename)
            print(f"Uploaded {filename}")
```

## Troubleshooting

### Common Issues

1. **Connection String Error**
   - Verify your connection string format
   - Check that your storage account name and key are correct

2. **Permission Errors**
   - Ensure your storage account has the necessary permissions
   - Check if the container exists and is accessible

3. **Network Issues**
   - Verify internet connectivity
   - Check firewall settings if applicable

4. **File Not Found**
   - Ensure local files exist before uploading
   - Check blob names when downloading

## License

This project is open source and available under the MIT License.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve this tool. 