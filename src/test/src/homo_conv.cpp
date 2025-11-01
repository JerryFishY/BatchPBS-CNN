#include "homo_conv.h"
#include <stdexcept>
#include <string>

HomoConv::HomoConv(
    seal::Cryptor& cryptor,
    size_t input_h,
    size_t input_w,
    size_t kernel_h,
    size_t kernel_w,
    size_t stride,
    size_t padding,
    const std::vector<std::vector<uint64_t>>& kernel,
    uint64_t Q)
    : cryptor_(cryptor),
      input_h_(input_h),
      input_w_(input_w),
      kernel_h_(kernel_h),
      kernel_w_(kernel_w),
      stride_(stride),
      padding_(padding),
      kernel_(kernel),
      Q_(Q == 0 ? seal::RLWEParamsLittle::plain_modulus : Q)
{
    // Validate kernel dimensions
    if (!kernel.empty()) {
        if (kernel.size() != kernel_h_) {
            throw std::invalid_argument("Kernel height does not match kernel vector size");
        }
        for (const auto& row : kernel) {
            if (row.size() != kernel_w_) {
                throw std::invalid_argument("Kernel width does not match kernel vector row size");
            }
        }
    } else {
        // Initialize kernel with zeros if not provided
        kernel_.resize(kernel_h_, std::vector<uint64_t>(kernel_w_, 0));
    }

    compute_output_dimensions();
}

void HomoConv::compute_output_dimensions() {
    // Standard convolution output size formula with padding
    // output_size = floor((input_size + 2*padding - kernel_size) / stride) + 1
    output_h_ = (input_h_ + 2 * padding_ - kernel_h_) / stride_ + 1;
    output_w_ = (input_w_ + 2 * padding_ - kernel_w_) / stride_ + 1;
}

void HomoConv::forward(
    const std::vector<seal::LWECipher>& input,
    std::vector<seal::LWECipher>& output) const
{
    // Validate input size
    if (input.size() != input_h_ * input_w_) {
        throw std::invalid_argument(
            "Input vector size (" + std::to_string(input.size()) + 
            ") does not match expected size (" + std::to_string(input_h_ * input_w_) + ")");
    }

    // Clear and resize output vector
    output.clear();
    output.reserve(output_h_ * output_w_);

    // Perform homomorphic convolution
    for (size_t i = 0; i < output_h_; ++i) {
        for (size_t j = 0; j < output_w_; ++j) {
            // Accumulator for the convolution result, initialized to encryption of 0
            seal::LWECipher accumulator_ct;
            cryptor_.lwe_init_zero(accumulator_ct);

            // Apply kernel to the input region
            for (size_t ki = 0; ki < kernel_h_; ++ki) {
                for (size_t kj = 0; kj < kernel_w_; ++kj) {
                    // Calculate input position considering padding
                    int input_row = static_cast<int>(i * stride_ + ki) - static_cast<int>(padding_);
                    int input_col = static_cast<int>(j * stride_ + kj) - static_cast<int>(padding_);

                    // Handle padding: if position is out of bounds, treat as zero
                    if (input_row < 0 || input_row >= static_cast<int>(input_h_) ||
                        input_col < 0 || input_col >= static_cast<int>(input_w_)) {
                        // Skip this position (equivalent to multiplying by zero)
                        continue;
                    }

                    // Get the input ciphertext at this position
                    size_t input_idx = static_cast<size_t>(input_row) * input_w_ + static_cast<size_t>(input_col);
                    const seal::LWECipher& input_ct = input[input_idx];
                    uint64_t weight = kernel_[ki][kj];

                    // If weight is zero, skip to avoid unnecessary operations
                    if (weight == 0) {
                        continue;
                    }

                    // Multiply input ciphertext by kernel weight
                    seal::LWECipher scaled_ct;
                    cryptor_.lwe_init_zero(scaled_ct);
                    cryptor_.lwe_mult(input_ct, weight, scaled_ct, Q_);

                    // Add to accumulator
                    cryptor_.lwe_add_inplace(accumulator_ct, scaled_ct, Q_);
                }
            }

            // Store the result for this output position
            output.push_back(accumulator_ct);
        }
    }
}
