# Training Models with 4 Classifiers

## Overview
YourFit AI now uses 4 state-of-the-art machine learning classifiers to provide the best Pakistani fashion recommendations:

1. **Random Forest** - Ensemble learning with multiple decision trees
2. **Gradient Boosting** - Sequential ensemble for error minimization
3. **Support Vector Machine (SVM)** - Optimal hyperplane classification
4. **K-Nearest Neighbors (KNN)** - Instance-based similarity learning

## Training the Models

### Step 1: Navigate to models directory
```bash
cd models
```

### Step 2: Run the training script
```bash
python train_model.py
```

### What Happens During Training:
- All 4 classifiers are trained on both male and female datasets
- Each classifier is evaluated on multiple metrics:
  - **Accuracy**: Overall correctness of predictions
  - **Precision**: Quality of positive predictions
  - **Recall**: Coverage of actual positives
  - **F1-Score**: Harmonic mean of precision and recall
  - **Cross-Validation Score**: Model generalization capability
  - **Training Time**: Speed of model training

### Step 3: View Results
After training completes:
1. Models are saved in `models/saved_models/` directory
2. Performance metrics are saved in `performance_metrics.json`
3. Console shows detailed comparison of all classifiers

### Step 4: View Performance Comparison
1. Start the Flask application:
   ```bash
   cd ../backend
   python app.py
   ```

2. Open browser and navigate to:
   ```
   http://localhost:5000/performance
   ```

3. You'll see:
   - Detailed performance tables for male and female models
   - Interactive charts comparing all classifiers
   - Key insights and recommendations

## Performance Metrics Explained

### Accuracy
Percentage of correct predictions out of all predictions made.
- **High accuracy** = Model makes correct predictions most of the time

### Precision
Of all items predicted as positive, how many are actually positive?
- **High precision** = Few false positives

### Recall
Of all actual positive items, how many did we correctly identify?
- **High recall** = Few false negatives

### F1-Score
Balanced measure combining precision and recall.
- **High F1** = Good balance between precision and recall

### Cross-Validation Score
Average accuracy across multiple data splits.
- **High CV score** = Model generalizes well to unseen data

### Training Time
Time taken to train the model.
- **Lower time** = Faster training, better for real-time updates

## Expected Results

### Random Forest
- ✅ High accuracy and robustness
- ✅ Good handling of non-linear relationships
- ⚠️ Moderate training time

### Gradient Boosting
- ✅ Often highest accuracy
- ✅ Excellent for complex patterns
- ⚠️ Slower training time

### SVM
- ✅ Good for high-dimensional data
- ✅ Effective with clear margins
- ⚠️ Sensitive to parameter tuning

### KNN
- ✅ Simple and intuitive
- ✅ Fast training
- ⚠️ Slower prediction time with large datasets

## Best Practices

1. **Retrain periodically** when you add new data
2. **Monitor performance** on the performance page
3. **Use the best model** for production (automatically selected)
4. **Keep metrics** for comparison over time

## Troubleshooting

### Issue: Models not training
- Check if datasets exist in `data/` directory
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### Issue: Low accuracy
- Check dataset quality and size
- Consider collecting more training data
- Adjust classifier hyperparameters

### Issue: Performance page shows error
- Ensure models are trained first
- Check if `performance_metrics.json` exists in `models/saved_models/`

## Technical Details

### Dataset Requirements
- Minimum 20 samples per class recommended
- Balanced distribution across classes preferred
- Clean, consistent feature values

### Model Selection
The system automatically selects the best-performing classifier for each recommendation slot based on accuracy during training.

### Scalability
All classifiers are optimized for the dataset size and can handle:
- Multiple body types
- Various occasions
- Gender-specific recommendations

## Contact
For questions or issues, please refer to the main README.md file.
