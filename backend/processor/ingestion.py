import os
import requests
import logging
from .core import ProcessorStage
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class PDFIngestionStage(ProcessorStage):
    """
    Handles secure ingestion of PDF files from local paths or GCS/URL.
    """
    
    def process(self, context: dict) -> dict:
        input_path = context.get('input_path')
        if not input_path:
            raise ValueError("No input_path provided in context")
            
        logger.info(f"Ingesting PDF from: {input_path}")
        
        file_path = self._resolve_file(input_path)
        
        # Basic validation
        if not self._is_pdf(file_path):
             raise ValueError("Input file is not a valid PDF")
             
        # Check file size (e.g. 50MB limit)
        if os.path.getsize(file_path) > 50 * 1024 * 1024:
            raise ValueError("File size exceeds 50MB limit")

        context['file_path'] = file_path
        context['ingestion_metadata'] = {
            'source': input_path,
            'size_bytes': os.path.getsize(file_path)
        }
        return context

    def _resolve_file(self, path: str) -> str:
        parsed = urlparse(path)
        if parsed.scheme in ('http', 'https'):
            return self._download_file(path)
        elif parsed.scheme == 'gs':
            return self._download_gcs(path)
        elif os.path.exists(path):
            return path
        else:
            raise FileNotFoundError(f"File not found: {path}")

    def _download_file(self, url: str) -> str:
        # Securely download to temp file
        local_filename = os.path.join("/tmp", os.path.basename(urlparse(url).path))
        # Ensure we don't overwrite blindly or traverse paths, simplistic here
        if not local_filename.endswith('.pdf'):
             local_filename += '.pdf'
             
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            with open(local_filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192): 
                    f.write(chunk)
        return local_filename

    def _download_gcs(self, gcs_uri: str) -> str:
        # Placeholder: In a real env, use google-cloud-storage
        # For now, assume local simulation or fail
        logger.warning("GCS download not fully implemented without credentials. Assuming local mock.")
        # Logic to use Google Cloud Storage client would go here
        raise NotImplementedError("GCS download requires google-cloud-storage library and creds")

    def _is_pdf(self, path: str) -> bool:
        try:
            with open(path, 'rb') as f:
                header = f.read(4)
                return header == b'%PDF'
        except Exception:
            return False
