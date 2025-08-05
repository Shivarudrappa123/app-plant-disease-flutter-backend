# Plant Disease Prediction System

This is a Python-based plant disease prediction system that uses deep learning to classify plant diseases from images.

## Requirements

- Python 3.8 or higher
- TensorFlow 2.x
- Other dependencies listed in `requirements.txt`

## Installation

1. Clone this repository
2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. The system uses a pre-trained MobileNetV2 model as the base model for feature extraction
2. The model is configured to classify 38 different plant disease classes
3. To use the system:

```python
from plant_disease_prediction import PlantDiseasePredictor

# Initialize the predictor
predictor = PlantDiseasePredictor()

# Make a prediction
result = predictor.predict('path_to_your_image.jpg')
print(result)
```

## Model Training

To train the model with your own dataset:

1. Prepare your dataset in the following structure:
```
dataset/
    train/
        class1/
            image1.jpg
            image2.jpg
        class2/
            image1.jpg
            image2.jpg
    validation/
        class1/
            image1.jpg
        class2/
            image1.jpg
```

2. Modify the `num_classes` parameter in the `PlantDiseasePredictor` class to match your number of classes
3. Train the model using TensorFlow's training APIs
4. Save the trained weights

## Notes

- The model uses transfer learning with MobileNetV2 as the base model
- Images are resized to 224x224 pixels before processing
- The model outputs both the predicted class and confidence score 