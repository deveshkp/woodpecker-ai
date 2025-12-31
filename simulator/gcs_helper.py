"""
GCS Helper - Generate signed URLs for thermal images
"""

import os
from datetime import timedelta
from google.cloud import storage
from dotenv import load_dotenv

load_dotenv()


class GCSHelper:
    """Helper class for Google Cloud Storage operations"""
    
    def __init__(self):
        self.bucket_name = os.getenv('GCS_BUCKET_NAME', 'wp-ai-bucket')
        self.image_prefix = os.getenv('GCS_IMAGE_PREFIX', 'photos/thermal_images')
        self.expiration_seconds = int(os.getenv('GCS_SIGNED_URL_EXPIRATION', '3600'))
        
        # Initialize GCS client
        credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        if not credentials_path:
            raise ValueError("GOOGLE_APPLICATION_CREDENTIALS not set in .env")
        
        self.storage_client = storage.Client()
        self.bucket = self.storage_client.bucket(self.bucket_name)
    
    def generate_signed_url(self, image_filename):
        """
        Generate a signed URL for a specific image
        
        Args:
            image_filename (str): Image filename (e.g., 'wpi_12.png')
        
        Returns:
            str: Signed URL with expiration
        """
        blob_name = f"{self.image_prefix}/{image_filename}"
        blob = self.bucket.blob(blob_name)
        
        # Generate signed URL with expiration
        url = blob.generate_signed_url(
            version="v4",
            expiration=timedelta(seconds=self.expiration_seconds),
            method="GET"
        )
        
        return url
    
    def generate_signed_urls_batch(self, image_filenames):
        """
        Generate signed URLs for multiple images
        
        Args:
            image_filenames (list): List of image filenames
        
        Returns:
            dict: Dictionary mapping filename to signed URL
        """
        urls = {}
        for filename in image_filenames:
            try:
                urls[filename] = self.generate_signed_url(filename)
            except Exception as e:
                print(f"Warning: Failed to generate URL for {filename}: {e}")
                urls[filename] = None
        
        return urls
    
    def get_all_image_urls(self):
        """
        Generate signed URLs for all 34 images (wpi_1.png to wpi_34.png)
        
        Returns:
            dict: Dictionary mapping filename to signed URL
        """
        image_filenames = [f"wpi_{i}.png" for i in range(1, 35)]
        return self.generate_signed_urls_batch(image_filenames)


if __name__ == "__main__":
    # Test the GCS helper
    print("Testing GCS Helper...")
    helper = GCSHelper()
    
    # Test single URL generation
    test_url = helper.generate_signed_url("wpi_12.png")
    print(f"\nSigned URL for wpi_12.png:")
    print(f"{test_url[:100]}...")
    
    # Test batch generation
    print("\nGenerating signed URLs for all 34 images...")
    all_urls = helper.get_all_image_urls()
    print(f"Successfully generated {len([u for u in all_urls.values() if u])} URLs")
