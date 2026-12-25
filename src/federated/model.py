
import torch
import torch.nn as nn


# Define a neural network for detecting fraudulent transactions
class FraudDetectionModel(nn.Module):

    def __init__(self, input_size=30):
        # Initialise the parent PyTorch model class
        super().__init__()

        # Build the neural network architecture
        self.network = nn.Sequential(

            # Input layer: accepts 30 transaction features
            # Hidden layer: learns patterns using 64 neurons
            nn.Linear(input_size, 64),

            # ReLU introduces non-linearity and helps learn complex patterns
            nn.ReLU(),

            # Second hidden layer: processes learned patterns using 32 neurons
            nn.Linear(64, 32),
            nn.ReLU(),

            # Output layer: produces one fraud classification score
            nn.Linear(32, 1)
        )

    def forward(self, x):
        # Pass input transaction features through the neural network
        # Returns a raw score (logit), not a probability
        return self.network(x)

"""
A few important concepts:
- nn.Linear: Fully connected neural network layer.
- ReLU: Activation function that introduces non-linearity.
- forward(): Defines how input data passes through the model.
- logit: Raw prediction score; we'll convert it into a probability later.
"""