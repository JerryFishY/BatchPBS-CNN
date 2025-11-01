#include "homo_relu.h"
#include "paramsets.h"

HomoReLU::HomoReLU(
    seal::Cryptor& cryptor,
    uint64_t Q,
    uint64_t Delta,
    uint64_t P)
    : cryptor_(cryptor),
      Q_(Q == 0 ? seal::RLWEParamsLittle::plain_modulus : Q),
      Delta_(Delta == 0 ? std::round((double)(Q == 0 ? seal::RLWEParamsLittle::plain_modulus : Q) / 512.0) : Delta),
      P_(P == 0 ? 512 : P),
      // Define ReLU function via DRaM programmable function
      // This lambda function decodes the plaintext, applies ReLU, and re-encodes it.
      dramOp_relu_([delta_capture = Delta_, p_capture = P_](int x, int t) -> int {
          // Decode: extract the value by dividing by Delta
          uint64_t decoded = std::round(static_cast<double>(x) / static_cast<double>(delta_capture));
          
          // Reduce mod plaintext modulus P
          uint64_t value = decoded % p_capture;

          // Apply ReLU: values < P/2 are positive (keep), values >= P/2 are negative (set to 0)
          uint64_t result = (value < p_capture / 2) ? value : 0;

          // Re-encode: multiply by Delta
          return static_cast<int>(result * delta_capture);
      }, "ReLU")
{
}

void HomoReLU::forward(
    const std::vector<seal::LWECipher>& input,
    std::vector<seal::LWECipher>& output) const
{
    // Batch_Customize expects input size to match RLWEParams::poly_modulus_degree
    // Pad the input if necessary
    size_t required_size = seal::RLWEParams::poly_modulus_degree;
    size_t input_size = input.size();
    
    std::vector<seal::LWECipher> padded_input;
    if (input_size < required_size) {
        // Need to pad: copy input and pad with zeros
        padded_input = input;
        padded_input.resize(required_size);
        
        // Pad with zero ciphertexts
        for (size_t i = input_size; i < required_size; ++i) {
            cryptor_.lwe_init_zero(padded_input[i]);
        }
    } else {
        // Input is already large enough, use as is
        padded_input = input;
    }
    
    // Apply ReLU to the entire vector using Batch_Customize (programmable bootstrapping)
    cryptor_.Batch_Customize(Q_, padded_input, output, dramOp_relu_);
    
    // Trim output back to original input size if we padded
    if (input_size < required_size) {
        output.resize(input_size);
    }
}

