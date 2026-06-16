import torch
import torch.nn as nn

class AliceBobNet(nn.Module):
    """
    Alice and Bob share the same 'Mix & Transform' architectural pattern.
    Alice maps [Plaintext, Key] -> Ciphertext
    Bob maps [Ciphertext, Key] -> Reconstructed Plaintext
    """
    def __init__(self, N):
        super(AliceBobNet, self).__init__()
        self.N = N
        
        # First fully-connected layer to allow bits to mix
        self.fc = nn.Linear(2 * N, 2 * N)
        
        # 1D Convolutional layers as specified in Section 2.5:
        # [kernel_size, input_depth, output_depth] with strides 1, 2, 1, 1
        self.conv1 = nn.Conv1d(in_channels=1, out_channels=2, kernel_size=4, stride=1, padding=2)
        self.conv2 = nn.Conv1d(in_channels=2, out_channels=4, kernel_size=2, stride=2, padding=0)
        self.conv3 = nn.Conv1d(in_channels=4, out_channels=4, kernel_size=1, stride=1, padding=0)
        self.conv4 = nn.Conv1d(in_channels=4, out_channels=1, kernel_size=1, stride=1, padding=0)
        
        self.sigmoid = nn.Sigmoid()
        self.tanh = nn.Tanh()

    def forward(self, input_vector, key_vector):
        # Concatenate inputs along the feature dimension
        x = torch.cat([input_vector, key_vector], dim=1)
        
        # Fully connected layer + Activation
        x = self.sigmoid(self.fc(x))
        
        # Reshape to 3D tensor for 1D convolution: (batch_size, channels, length)
        x = x.unsqueeze(1)
        
        # Conv 1 (Pad handling to match exact 2N sequence length before downsampling)
        x = self.sigmoid(self.conv1(x))
        x = x[:, :, :2 * self.N]
        
        # Conv 2, 3, and 4
        x = self.sigmoid(self.conv2(x))
        x = self.sigmoid(self.conv3(x))
        x = self.tanh(self.conv4(x))  # Maps output domain cleanly to [-1, 1]
        
        # Squeeze channel dimension back out
        return x.squeeze(1)


class EveNet(nn.Module):
    """
    Eve only intercepts the Ciphertext and does not possess the secret key.
    Eve maps [Ciphertext] -> Reconstructed Plaintext
    """
    def __init__(self, N):
        super(EveNet, self).__init__()
        self.N = N
        
        # Eve's first fully connected layer maps N inputs to 2N outputs
        self.fc = nn.Linear(N, 2 * N)
        
        self.conv1 = nn.Conv1d(in_channels=1, out_channels=2, kernel_size=4, stride=1, padding=2)
        self.conv2 = nn.Conv1d(in_channels=2, out_channels=4, kernel_size=2, stride=2, padding=0)
        self.conv3 = nn.Conv1d(in_channels=4, out_channels=4, kernel_size=1, stride=1, padding=0)
        self.conv4 = nn.Conv1d(in_channels=4, out_channels=1, kernel_size=1, stride=1, padding=0)
        
        self.sigmoid = nn.Sigmoid()
        self.tanh = nn.Tanh()

    def forward(self, ciphertext):
        x = self.sigmoid(self.fc(ciphertext))
        x = x.unsqueeze(1)
        
        x = self.sigmoid(self.conv1(x))
        x = x[:, :, :2 * self.N]
        
        x = self.sigmoid(self.conv2(x))
        x = self.sigmoid(self.conv3(x))
        x = self.tanh(self.conv4(x))
        
        return x.squeeze(1)
