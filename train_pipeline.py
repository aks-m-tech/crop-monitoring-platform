"""Train all models for the AI-Driven Crop Monitoring Platform.

Usage:
    python train_pipeline.py              # Train with existing data
    python train_pipeline.py --generate    # Generate fresh synthetic data and train
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pipeline.train import train_all_models


def main():
    parser = argparse.ArgumentParser(description="Train crop monitoring ML models")
    parser.add_argument("--generate", action="store_true", help="Force regenerate training data")
    args = parser.parse_args()

    print("=" * 60)
    print("AI-Driven Crop Monitoring - Model Training Pipeline")
    print("=" * 60)

    results = train_all_models(force_generate=args.generate)

    print("\n" + "=" * 60)
    print("Training Summary")
    print("=" * 60)
    for task, metrics in results.items():
        print(f"  {task}: accuracy = {metrics['accuracy']:.4f}, classes = {metrics['classes']}")
    print("\nModels saved to: models/checkpoints/")
    print("Ready to run: streamlit run app.py")


if __name__ == "__main__":
    main()
