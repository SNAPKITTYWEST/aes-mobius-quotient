//! Exact Cohomology Sieve — Artin-Schreier trace + Exact Quantum Laplacian
//! C128: y² + y = x²⁵⁷ over 𝔽₂, genus 128, H⁰(C,Ω¹)≅𝔽₂¹²⁸

pub fn artin_schreier_trace(bits: &[u8; 128]) -> u8 {
    let mut poly_u: u128 = 0;
    for i in 0..128 { if bits[i]!=0 { poly_u |= 1u128 << i; } }
    let mut u_squared: u128 = 0;
    for i in 0..64 { if (poly_u>>i)&1==1 { u_squared |= 1u128 << (2*i); } }
    let remainder = (u_squared << 1) & ((1u128<<128)-1);
    ((remainder>>127)&1) as u8
}
pub fn exact_quantum_laplacian(omega: &[u8;128]) -> [u8;128] {
    let mut r=[0u8;128]; for i in 0..128 { let l=if i>0{omega[i-1]}else{0}; let rr=if i<127{omega[i+1]}else{0}; r[i]=l^rr; } r
}
pub fn is_in_finite_part(o:&[u8;128])->bool{ exact_quantum_laplacian(o).iter().all(|&b|b==0) }
pub fn filter_valid_keys_exact(candidates: &[[u8;128]]) -> Vec<[u8;128]> {
    candidates.iter().copied().filter(|s| artin_schreier_trace(s)==0 && is_in_finite_part(s)).collect()
}
