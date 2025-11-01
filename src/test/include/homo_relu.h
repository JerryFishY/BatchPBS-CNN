#pragma once
#include "cryptor.h"
#include <vector>
#include <cstdint>

/**
 * @class HomoReLU
 * @brief Homomorphic encryption-based ReLU activation layer
 * 
 * This class implements a ReLU activation layer that operates on encrypted data
 * using LWE ciphertexts. It stores the necessary parameters and provides a
 * forward function to perform homomorphic ReLU operations via programmable bootstrapping.
 */
class HomoReLU {
public:
    /**
     * @brief Constructor for HomoReLU
     * @param cryptor Reference to the Cryptor instance for homomorphic operations
     * @param Q Modulus Q for LWE operations (default: seal::RLWEParamsLittle::plain_modulus)
     * @param Delta Scaling factor for plaintext encoding (default: Q/512)
     * @param P Plaintext modulus (default: 512)
     */
    HomoReLU(
        seal::Cryptor& cryptor,
        uint64_t Q = 0,  // 0 means use default: seal::RLWEParamsLittle::plain_modulus
        uint64_t Delta = 0,  // 0 means use default: Q/512
        uint64_t P = 512  // Plaintext modulus (2^plaintext_data_width)
    );

    /**
     * @brief Forward pass of the ReLU layer
     * @param input Input vector of encrypted LWE ciphertexts
     * @param output Output vector of encrypted LWE ciphertexts (same size as input)
     */
    void forward(
        const std::vector<seal::LWECipher>& input,
        std::vector<seal::LWECipher>& output
    ) const;

private:
    // Reference to Cryptor for homomorphic operations
    seal::Cryptor& cryptor_;

    // LWE modulus for operations
    uint64_t Q_;

    // Scaling factor for plaintext encoding
    uint64_t Delta_;

    // Plaintext modulus
    uint64_t P_;

    // DRaM operation for ReLU
    seal::util::DRaMOp dramOp_relu_;
};

