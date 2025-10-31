def compute_poly_coeffs(f_values, p):
    """
    Computes the coefficients of a polynomial equivalent to a function f: Z_p -> Z_p.

    The function f is provided as a list of its values [f(0), f(1), ..., f(p-1)].
    The formula used is adapted from the provided text:
    f'(x) = f(0) - sum_{i=1}^{p-1} x^i * ( sum_{a=0}^{p-1} f(a) * a^{p-1-i} )

    Args:
        f_values (list[int]): A list of p integers representing the values of the
                              function f for inputs 0 to p-1.
        p (int): A prime modulus.

    Returns:
        list[int]: A list of p integers representing the coefficients of the
                   polynomial [c_0, c_1, ..., c_{p-1}], where c_i is the
                   coefficient of x^i.
    """
    if len(f_values) != p:
        raise ValueError(f"The list of function values must have length p={p}.")

    # Initialize the coefficient list for the polynomial of degree p-1
    # coeffs[i] will be the coefficient of x^i
    coeffs = [0] * p

    # The constant term (coefficient of x^0) is f(0)
    coeffs[0] = f_values[0] % p

    # Calculate coefficients for x^i where i is from 1 to p-1
    for i in range(1, p):
        # This is the inner sum: sum_{a=0}^{p-1} f(a) * a^{p-1-i}
        inner_sum = 0
        for a in range(p):
            # Calculate a^(p-1-i) mod p.
            # pow(base, exp, mod) is efficient for modular exponentiation.
            # Python's pow(0, 0) is 1.
            term_exp = pow(a, p - 1 - i, p)
            
            # Calculate f(a) * a^(p-1-i) mod p
            term = (f_values[a] * term_exp) % p
            
            # Add to the running sum
            inner_sum = (inner_sum + term) % p
            
        # The coefficient of x^i is the negative of the inner sum, modulo p.
        # (-inner_sum) % p correctly handles the modulus for negative numbers.
        coeffs[i] = (-inner_sum) % p
        
    return coeffs

def print_polynomial(coeffs, p):
    """Helper function to print the polynomial in a readable format."""
    poly_str = []
    for i, c in enumerate(coeffs):
        if c == 0:
            continue
        if i == 0:
            poly_str.append(str(c))
        elif i == 1:
            if c == 1:
                poly_str.append("x")
            else:
                poly_str.append(f"{c}*x")
        else:
            if c == 1:
                poly_str.append(f"x^{i}")
            else:
                poly_str.append(f"{c}*x^{i}")
    
    if not poly_str:
        return "0"
        
    # Join with '+' and format for readability
    return " + ".join(poly_str) + f" (mod {p})"


# --- Example Usage ---

# As per Lemma 4.1, let's use a prime p. Let p = 5.
p = 5

# Let's define a function f(x) = x^3 + 2x over Z_5.
# We need to provide the program with the values of f(x) for x = 0, 1, 2, 3, 4.
# f(0) = 0^3 + 2*0 = 0
# f(1) = 1^3 + 2*1 = 3
# f(2) = 2^3 + 2*2 = 8 + 4 = 12 = 2 (mod 5)
# f(3) = 3^3 + 2*3 = 27 + 6 = 33 = 3 (mod 5)
# f(4) = 4^3 + 2*4 = 64 + 8 = 72 = 2 (mod 5)

f_values_example = [0, 3, 2, 3, 2]

print(f"Let p = {p}")
print(f"Let f(x) be a function with values f = {f_values_example} for x in [0, 1, 2, 3, 4].")
print("-" * 30)

# Compute the coefficients of the equivalent polynomial f'(x)
coefficients = compute_poly_coeffs(f_values_example, p)

print(f"Computed coefficient list [c_0, c_1, c_2, ...]:")
print(coefficients)
print()
print(f"This corresponds to the polynomial f'(x):")
print(print_polynomial(coefficients, p))