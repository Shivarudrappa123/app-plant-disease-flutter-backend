from plant_disease_prediction import PlantDiseasePredictor
import argparse
import os

def main():
    parser = argparse.ArgumentParser(description='Train the plant disease prediction model')
    parser.add_argument('--train_dir', type=str, required=True, help='Path to training data directory')
    parser.add_argument('--validation_dir', type=str, required=True, help='Path to validation data directory')
    parser.add_argument('--batch_size', type=int, default=32, help='Batch size for training')
    parser.add_argument('--epochs', type=int, default=20, help='Number of epochs to train')
    parser.add_argument('--learning_rate', type=float, default=0.001, help='Learning rate for training')
    parser.add_argument('--output_model', type=str, default='trained_model.h5', help='Path to save the trained model')
    
    args = parser.parse_args()
    
    # Validate directories
    if not os.path.exists(args.train_dir):
        raise ValueError(f"Training directory {args.train_dir} does not exist")
    if not os.path.exists(args.validation_dir):
        raise ValueError(f"Validation directory {args.validation_dir} does not exist")
    
    # Initialize the predictor
    predictor = PlantDiseasePredictor()
    
    print("Starting model training...")
    print(f"Training data directory: {args.train_dir}")
    print(f"Validation data directory: {args.validation_dir}")
    print(f"Batch size: {args.batch_size}")
    print(f"Epochs: {args.epochs}")
    print(f"Learning rate: {args.learning_rate}")
    
    # Train the model
    history = predictor.train(
        args.train_dir,
        args.validation_dir,
        batch_size=args.batch_size,
        epochs=args.epochs,
        learning_rate=args.learning_rate
    )
    
    # Save the model
    predictor.save_model(args.output_model)
    print(f"\nModel saved to {args.output_model}")
    
    # Print training results
    print("\nTraining completed!")
    print(f"Final training accuracy: {history.history['accuracy'][-1]:.4f}")
    print(f"Final validation accuracy: {history.history['val_accuracy'][-1]:.4f}")

if __name__ == "__main__":
    main() 