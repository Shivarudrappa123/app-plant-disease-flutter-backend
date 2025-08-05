from plant_disease_prediction import PlantDiseasePredictor
import argparse
import os

# Dictionary mapping class indices to disease names
DISEASE_CLASSES = {
    0: "Pepper Bell Bacterial Spot",
    1: "Pepper Bell Healthy",
    2: "Potato Early Blight",
    3: "Potato Healthy",
    4: "Potato Late Blight",
    5: "Tomato Bacterial Spot",
    6: "Tomato Early Blight",
    7: "Tomato Healthy",
    8: "Tomato Late Blight",
    9: "Tomato Leaf Mold",
    10: "Tomato Septoria Leaf Spot",
    11: "Tomato Spider Mites",
    12: "Tomato Target Spot",
    13: "Tomato Mosaic Virus",
    14: "Tomato Yellow Leaf Curl Virus"
}

def predict_image(model_path, image_path):
    """
    Predict disease from an image using the trained model
    """
    # Check if files exist
    if not os.path.exists(model_path):
        print(f"Error: Model file '{model_path}' not found!")
        return
    
    if not os.path.exists(image_path):
        print(f"Error: Image file '{image_path}' not found!")
        return
    
    # Initialize predictor with trained weights
    predictor = PlantDiseasePredictor(model_path=model_path)
    
    # Make prediction
    result = predictor.predict(image_path)
    
    if 'error' in result:
        print(f"Error during prediction: {result['error']}")
        return
    
    # Get prediction results
    predicted_class = result['class']
    confidence = result['confidence'] * 100  # Convert to percentage
    
    # Get disease name
    disease_name = DISEASE_CLASSES.get(predicted_class, "Unknown Disease")
    
    # Print results
    print("\nPrediction Results:")
    print("=" * 50)
    print(f"Disease: {disease_name}")
    print(f"Confidence: {confidence:.2f}%")
    print("=" * 50)
    
    # Print recommendations based on disease
    if disease_name != "Unknown Disease":
        if "Healthy" in disease_name:
            print("\nRecommendation: Plant is healthy! Continue with regular care.")
        else:
            print("\nRecommendations:")
            print("1. Isolate affected plants to prevent spread")
            print("2. Remove and destroy severely infected plant parts")
            print("3. Consider appropriate fungicide/pesticide treatment")
            print("4. Improve air circulation around plants")
            print("5. Consult a local agricultural expert for specific treatment")

def main():
    parser = argparse.ArgumentParser(description='Predict plant disease from an image')
    parser.add_argument('--model', type=str, default='best_model.h5',
                      help='Path to the trained model file (default: best_model.h5)')
    parser.add_argument('--image', type=str, required=True,
                      help='Path to the image file to analyze')
    
    args = parser.parse_args()
    predict_image(args.model, args.image)

if __name__ == "__main__":
    main() 