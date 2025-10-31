# The operation count of the Linear Transformation (LT) and polynomial evaluation
import math

#Limb level operations
def NTTOps(N):
    return N*math.log2(N)//2 

def INTTOps(N):
    return N*math.log2(N)//2 

def EleMultOps(N):
    return N

#Kernel Level Operations
def ModUpOps(N, L, dnum):
    return L*INTTOps(N) + dnum * L * NTTOps(N)

def KeyMultOps(dnum, L, N):
    return 2*dnum*L*EleMultOps(N)

def ModDownOps(alpha, L, N):
    return alpha * INTTOps(N) + L*NTTOps(N) + alpha*N*L

def ModDownOps(alpha, L, N):
    return alpha * INTTOps(N) + L*NTTOps(N) + alpha*N*L

def BSGSRotOps(baby_step, giant_step, N, L, dnum, alpha):
    RotationOps = ModUpOps(N, L, dnum)+KeyMultOps(dnum, L, N)+ModDownOps(alpha, L, N)
    return (baby_step-1) * RotationOps + (giant_step-1) * RotationOps

def BSGSCPOps(baby_step, giant_step, N, L, dnum, alpha):
    return 2 * EleMultOps(N) * L * baby_step * giant_step

def KSKAcess(baby_step, giant_step, dnum, L, N):
    return (baby_step+giant_step-2) * (dnum * L * N) * 2

def PlainAccess(baby_step, giant_step, L, N, dnum):
    return (baby_step*giant_step) * (L * N) * 2

def PrecompOps(baby_step, giant_step, L0, Np, N, alpha, dnum):
    # RelinOps = ModUpOps(N, L, dnum)+KeyMultOps(dnum, L, N)+ModDownOps(alpha, L, N)
    Degree_List = [i for i in range(baby_step-1)]+[i*baby_step for i in range(giant_step-1)]
    TotalOps = 0
    CPOps = 0
    RotOps = 0
    for i in range(len(Degree_List)):
        L = get_poly_level(Degree_List[i], L0)
        RelinOps = ModUpOps(N, L, dnum)+KeyMultOps(dnum, L, N)+ModDownOps(alpha, L, N)
        RotOps += RelinOps
    for i in range(Np):
        L = get_poly_level(Np, L0)
        CPOps_i = 4 * EleMultOps(N) * L
        CPOps += CPOps_i
    for i in range(giant_step -1):
        RelinOps2 = ModUpOps(N, L, dnum)+KeyMultOps(dnum, L, N)+ModDownOps(alpha, L, N)
        RotOps += RelinOps2
    return CPOps + RotOps

def PolyAccess(baby_step, giant_step, L0, Np, N, dnum):
    Degree_List = [i for i in range(baby_step-1)]+[i*baby_step for i in range(giant_step-1)]
    
    Precomp_Access = 0
    Ele_Access = 0

    for i in range(len(Degree_List)):
        L = get_poly_level(Degree_List[i], L0)
        Precomp_Access += 2 * L * N + dnum * L * N * 2

    for i in range(Np):
        L = get_poly_level(Np, L0)
        Ele_Access += 3 * L * N

    return Precomp_Access+Ele_Access, Precomp_Access, Ele_Access

def BatchPBS_analysis(L0, Np, Polybaby_step, Polygiant_step):
    # Parameter Set
    N = 16384 # BFV slots
    ModuliSize = 4 # Bytes
    nt = 1024 # TFHE mask length
    L = L0
    dnum = 4
    alpha = (L+1)//dnum
    # Start with the LT
    LTbaby_step, LTgiant_step = 32, 32

    LTTotalRotOps = BSGSRotOps(LTbaby_step, LTgiant_step, N, L, dnum, alpha)+BSGSCPOps(LTbaby_step, LTgiant_step, N, L, dnum, alpha)
    KSKAccess_E = KSKAcess(LTbaby_step, LTgiant_step, dnum, L, N)
    PlainAccess_E = PlainAccess(LTbaby_step, LTgiant_step, L, N, dnum)
    LTTotalAccess = KSKAccess_E+PlainAccess_E
    AI_LT = LTTotalRotOps/LTTotalAccess
    
    # Polybaby_step, Polygiant_step = 768, 1024
    Polybaby_step, Polygiant_step = 256, 256

    Precomp_Ops = PrecompOps(Polybaby_step, Polygiant_step, L0, Np, N,dnum , alpha)
    Poly_Access, Poly_Access_KSK,Poly_Access_Others = PolyAccess(Polybaby_step, Polygiant_step, L0, Np, N, dnum)
    AI_precomp = Precomp_Ops/Poly_Access

    # StC
    StCTotalRotOps = BSGSRotOps(8, 8, N, 3, dnum, alpha)+BSGSCPOps(8, 8, N, 3, dnum, alpha)
    StCTotalAccess = KSKAcess(8, 8, dnum, 3, N)+PlainAccess(8, 8, 3, N, dnum)

    #Total 
    TotalAccess = Poly_Access+LTTotalAccess+StCTotalAccess
    print(f"AI_LT: {AI_LT}, AI_precomp: {AI_precomp}")
    print(f"Total AI: {(LTTotalRotOps+Precomp_Ops)/(Poly_Access+LTTotalAccess)}")
    print(f"KSKAccess_E: {KSKAccess_E/LTTotalAccess}, PlainAccess_E: {PlainAccess_E/LTTotalAccess}")
    print(f"PolyKSK: {Poly_Access_KSK/Poly_Access}, PolyOthers: {Poly_Access_Others/Poly_Access}")
    # print(f"Poly_Access_KSK: {Poly_Access_KSK*ModuliSize/1024/1024/1024} GB")
    # print(f"Poly_Access_Others: {Poly_Access_Others*ModuliSize/1024/1024/1024} GB")
    # print(f"Poly_Access: {Poly_Access*ModuliSize/1024/1024/1024} GB")
    # print(f"LTTotalAccess: {LTTotalAccess*ModuliSize/1024/1024/1024} GB")
    # print(f"StC Access: {StCTotalAccess/1024/1024/1024} GB")

    # print(f"PolyAccess Ratio: {Poly_Access/TotalAccess}")
    # print(f"LTAccess Ratio: {LTTotalAccess/TotalAccess}")
    # print(f"StCAccess Ratio: {StCTotalAccess/TotalAccess}")
    # print(f"PolyMult AI: {AI_precomp}")
    # print(f"LT AI: {AI_LT}")

def get_poly_level(degree, initial_level):
    """
    Get the HE level for a polynomial term based on its degree.
    Pattern: x^2 uses L, x^3&x^4 use L-1, x^5-x^8 use L-2, etc.
    """
    if degree <= 1:
        return initial_level
    elif degree == 2:
        return initial_level
    else:
        # Level decreases by 1 for each power of 2 range
        level_reduction = math.floor(math.log2(degree))
        return max(1, initial_level - level_reduction + 1)

def Hardware_Performance_analysis(L0, Np, Polybaby_step, Polygiant_step):
    # Parameter Set
    N = 16384 # BFV slots
    ModuliSize = 4 # Bytes
    nt = 1024 # TFHE mask length
    L = L0
    dnum = 4
    alpha = (L+1)//dnum
    # Start with the LT
    LT_ModUp = 3
    LT_KeyMult = 8+8+4+8+8+8-6
    LT_ModDown = 3
    LT_CPMult = 64+32+64
    # The HMatMul procedure:
    # The NMP case: LT_CPMult times plaintext/key/ciphertext NMP load & LT_CPMult times ciphertext xPU load 
    # The XPU case: LT_KeyMult times key & LT_CPMult times plaintext xPU load
    # Note, the ciphertext:  2*N*L elements, the plaintext: N*L elements, the key switch key: dnum*N*(L+alpha)*2 elements
    NMPcase_NMP_LOAD = LT_CPMult * (N*L*2+N*L+dnum*N*(L+alpha)*2)
    NMPcase_XPU_LOAD = LT_CPMult * (N*L*2)
    XPUcase_XPU_LOAD = LT_KeyMult * (dnum*N*(L+alpha)*2) + LT_CPMult * (N*L)

    # The HPolyMult Computation
    # The Precomputation Phase
    # The XPU case: one ciphertext-ciphertext computation require one ciphertext load and one key load
    # The NMP case: one key load for NMP and one ciphertext load for XPU
    Degree_List = [i for i in range(Polybaby_step-1)]+[i*Polybaby_step for i in range(Polygiant_step-1)]
    
    for i in range(len(Degree_List)):
        L = get_poly_level(Degree_List[i], L0)
        NMPcase_NMP_LOAD += dnum * (L+alpha) * N * 2
        NMPcase_XPU_LOAD += L * N * 2
        XPUcase_XPU_LOAD += dnum * (L+alpha) * N * 2 + L * N * 2
    # The reduction phase
    # The XPU case: one CPMult require one ciphertext load 
    # The NMP case: one CPMult require one ciphertext load
    for i in range(Np):
        L = get_poly_level(Np, L0)
        NMPcase_NMP_LOAD += L * N * 2
        XPUcase_XPU_LOAD += L * N * 2

    # print(f"NMPcase_NMP_LOAD: {NMPcase_NMP_LOAD * ModuliSize/1024/1024/1024} GB, NMPcase_XPU_LOAD: {NMPcase_XPU_LOAD * ModuliSize/1024/1024/1024} GB")
    # print(f"XPUcase_XPU_LOAD: {XPUcase_XPU_LOAD * ModuliSize/1024/1024/1024} GB")
    # The ratio, amortized to XPUcase_XPU_LOAD
    # print(f"NMPcase_NMP_LOAD ratio: {NMPcase_NMP_LOAD / XPUcase_XPU_LOAD}, NMPcase_XPU_LOAD ratio: {NMPcase_XPU_LOAD / XPUcase_XPU_LOAD}")
    # The amortized latency
    print(f"NMPcase_NMP_LOAD ratio: {NMPcase_NMP_LOAD / XPUcase_XPU_LOAD/16}, NMPcase_XPU_LOAD ratio: {NMPcase_XPU_LOAD / XPUcase_XPU_LOAD}")

Np1 = 65537 # PolyMult Degree
Np2 = 768*1024+1 # PolyMult Degree
Np3 = 1024

L0 = 21
# BatchPBS_analysis(L0,Np1,256,256)
Hardware_Performance_analysis(L0,Np1,256,256)
L0 = 25
# BatchPBS_analysis(L0,Np2,768,1024)
Hardware_Performance_analysis(L0,Np2,768,1024)
L0 =15
# BatchPBS_analysis(L0,Np3,32,32)
Hardware_Performance_analysis(L0,Np3,32,32)
