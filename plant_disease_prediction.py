import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D
from tensorflow.keras.models import Model
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
import numpy as np
from PIL import Image
import os
import platform

class PlantDiseasePredictor:
    def __init__(self, model_path=None):
        self.image_size = (224, 224)
        self.num_classes = 15  # Updated to match actual number of classes
        self.model = self._build_model()
        if model_path and os.path.exists(model_path):
            self.model.load_weights(model_path)

    def _build_model(self):
        # Load pre-trained MobileNetV2 model
        base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(*self.image_size, 3))
        
        # Add custom layers for plant disease classification
        x = base_model.output
        x = GlobalAveragePooling2D()(x)
        x = Dense(512, activation='relu')(x)  # Reduced from 1024 to 512
        predictions = Dense(self.num_classes, activation='softmax')(x)
        
        model = Model(inputs=base_model.input, outputs=predictions)
        
        # Freeze the base model layers
        for layer in base_model.layers:
            layer.trainable = False
            
        return model

    def preprocess_image(self, image_path):
        """Preprocess the input image for prediction"""
        img = Image.open(image_path)
        img = img.resize(self.image_size)
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        return img_array

    def predict(self, image_path):
        """Predict plant disease from an image"""
        try:
            # Preprocess the image
            processed_image = self.preprocess_image(image_path)
            
            # Make prediction
            predictions = self.model.predict(processed_image)
            predicted_class = np.argmax(predictions[0])
            confidence = predictions[0][predicted_class]
            
            return {
                'class': predicted_class,
                'confidence': float(confidence)
            }
        except Exception as e:
            return {'error': str(e)}

    def train(self, train_dir, validation_dir, batch_size=32, epochs=20, learning_rate=0.001):
        """Train the model on the provided dataset"""
        # Data augmentation for training
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            fill_mode='nearest',
            zoom_range=0.2,
            shear_range=0.2
        )

        # Only rescaling for validation
        validation_datagen = ImageDataGenerator(rescale=1./255)

        # Create data generators
        train_generator = train_datagen.flow_from_directory(
            train_dir,
            target_size=self.image_size,
            batch_size=batch_size,
            class_mode='categorical',
            shuffle=True
        )

        validation_generator = validation_datagen.flow_from_directory(
            validation_dir,
            target_size=self.image_size,
            batch_size=batch_size,
            class_mode='categorical',
            shuffle=False
        )

        # Compile the model
        self.model.compile(
            optimizer=Adam(learning_rate=learning_rate),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )

        # Callbacks
        checkpoint = ModelCheckpoint(
            'best_model.h5',
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        )
        
        early_stopping = EarlyStopping(
            monitor='val_accuracy',
            patience=5,
            restore_best_weights=True
        )

        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.2,
            patience=3,
            min_lr=1e-6,
            verbose=1
        )

        # Configure training parameters based on platform
        training_params = {
            'x': train_generator,
            'steps_per_epoch': train_generator.samples // batch_size,
            'epochs': epochs,
            'validation_data': validation_generator,
            'validation_steps': validation_generator.samples // batch_size,
            'callbacks': [checkpoint, early_stopping, reduce_lr]
        }

        # Add multiprocessing only on non-Windows platforms
        if platform.system() != 'Windows':
            training_params.update({
                'workers': 4,
                'use_multiprocessing': True,
                'max_queue_size': 10
            })

        # Train the model
        print("Starting training...")
        print(f"Training samples: {train_generator.samples}")
        print(f"Validation samples: {validation_generator.samples}")
        print(f"Batch size: {batch_size}")
        print(f"Epochs: {epochs}")
        
        history = self.model.fit(**training_params)
        return history

    def save_model(self, filepath):
        """Save the model weights"""
        self.model.save_weights(filepath)

def main():
    # Example usage
    predictor = PlantDiseasePredictor()
    
    # Example of how to train the model
    print("To train the model:")
    print("1. Prepare your dataset in the following structure:")
    print("   dataset/")
    print("       train/")
    print("           class1/")
    print("               image1.jpg")
    print("               image2.jpg")
    print("           class2/")
    print("               image1.jpg")
    print("               image2.jpg")
    print("       validation/")
    print("           class1/")
    print("               image1.jpg")
    print("           class2/")
    print("               image1.jpg")
    print("\n2. Train the model:")
    print("   history = predictor.train('dataset/train', 'dataset/validation')")
    print("\n3. Save the model:")
    print("   predictor.save_model('trained_model.h5')")
    print("\n4. Make predictions:")
    print("   result = predictor.predict('path_to_image.jpg')")

if __name__ == "__main__":
    main() 