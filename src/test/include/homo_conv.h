#pragma once
#include "cryptor.h"
#include <vector>
#include <cstdint>
#include <cstddef>

/**
 * @class HomoConv
 * @brief Homomorphic encryption-based 2D convolution layer
 * 
 * This class implements a 2D convolution layer that operates on encrypted data
 * using LWE ciphertexts. It stores the convolution layer parameters and
 * provides a forward function to perform homomorphic convolution operations.
 */
class HomoConv {
public:
    /**
     * @brief Constructor for HomoConv
     * @param cryptor Reference to the Cryptor instance for homomorphic operations
     * @param input_h Height of the input tensor
     * @param input_w Width of the input tensor
     * @param kernel_h Height of the convolution kernel
     * @param kernel_w Width of the convolution kernel
     * @param stride Stride value for convolution (default: 1)
     * @param padding Padding value (default: 0)
     * @param kernel 2D vector containing kernel weights
     * @param Q Modulus Q for LWE operations (default: seal::RLWEParamsLittle::plain_modulus)
     */
    HomoConv(
        seal::Cryptor& cryptor,
        size_t input_h,
        size_t input_w,
        size_t kernel_h,
        size_t kernel_w,
        size_t stride = 1,
        size_t padding = 0,
        const std::vector<std::vector<uint64_t>>& kernel = {},
        uint64_t Q = 0  // 0 means use default: seal::RLWEParamsLittle::plain_modulus
    );

    /**
     * @brief Forward pass of the convolution layer
     * @param input Input vector of encrypted LWE ciphertexts (size should be input_h * input_w)
     * @param output Output vector of encrypted LWE ciphertexts (size will be output_h * output_w)
     */
    void forward(
        const std::vector<seal::LWECipher>& input,
        std::vector<seal::LWECipher>& output
    ) const;

private:
    // Reference to Cryptor for homomorphic operations
    seal::Cryptor& cryptor_;

    // Convolution layer parameters
    size_t input_h_;
    size_t input_w_;
    size_t kernel_h_;
    size_t kernel_w_;
    size_t stride_;
    size_t padding_;
    size_t output_h_;
    size_t output_w_;

    // Kernel weights (stored as 2D vector)
    std::vector<std::vector<uint64_t>> kernel_;

    // LWE modulus for operations
    uint64_t Q_;

    /**
     * @brief Compute output dimensions based on input, kernel, stride, and padding
     */
    void compute_output_dimensions();
};
