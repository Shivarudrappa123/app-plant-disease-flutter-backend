import os
import shutil
from sklearn.model_selection import train_test_split
import random

def create_train_val_split(source_dir, train_dir, val_dir, val_split=0.2):
    """Split the dataset into training and validation sets"""
    # Create directories if they don't exist
    os.makedirs(train_dir, exist_ok=True)
    os.makedirs(val_dir, exist_ok=True)
    
    # Get all class directories (excluding the PlantVillage subdirectory)
    classes = [d for d in os.listdir(source_dir) 
              if os.path.isdir(os.path.join(source_dir, d)) 
              and d != "PlantVillage"]
    
    print(f"Found {len(classes)} classes: {', '.join(classes)}")
    
    for class_name in classes:
        # Create class directories in train and val
        os.makedirs(os.path.join(train_dir, class_name), exist_ok=True)
        os.makedirs(os.path.join(val_dir, class_name), exist_ok=True)
        
        # Get all images for this class
        class_dir = os.path.join(source_dir, class_name)
        images = [f for f in os.listdir(class_dir) 
                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not images:
            print(f"Warning: No images found in {class_name}")
            continue
            
        # Split into train and validation
        train_images, val_images = train_test_split(
            images, 
            test_size=val_split, 
            random_state=42
        )
        
        # Copy images to respective directories
        for img in train_images:
            src = os.path.join(class_dir, img)
            dst = os.path.join(train_dir, class_name, img)
            shutil.copy2(src, dst)
            
        for img in val_images:
            src = os.path.join(class_dir, img)
            dst = os.path.join(val_dir, class_name, img)
            shutil.copy2(src, dst)
        
        print(f"Processed {class_name}:")
        print(f"  - Training images: {len(train_images)}")
        print(f"  - Validation images: {len(val_images)}")

def main():
    # Define directories
    source_dir = "PlantVillage"  # Your PlantVillage dataset directory
    train_dir = "dataset/train"
    val_dir = "dataset/validation"
    
    print("Preparing dataset...")
    create_train_val_split(source_dir, train_dir, val_dir)
    print("\nDataset preparation completed!")
    print(f"Training data: {train_dir}")
    print(f"Validation data: {val_dir}")

if __name__ == "__main__":
    main() 