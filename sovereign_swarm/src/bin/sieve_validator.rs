use aes_mobius_quotient::sieve::{key_schedule_differential, extract_round8_subkey_diff};

fn main() {
    let delta_k_master = [
        0x01, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00
    ];
    println!("INIT: Master Key Differential ΔK");
    println!("ΔK: {:02x?}", delta_k_master);
    let (delta_w, active_sboxes) = key_schedule_differential(&delta_k_master);
    println!("\nEXEC: Differential Expansion Graph");
    for (i, w) in delta_w.iter().enumerate() {
        let is_sbox_round = i >= 4 && i % 4 == 0;
        let marker = if is_sbox_round { " [SubWord Trigger]" } else { "" };
        println!("ΔW[{:02}] = {:02x} {:02x} {:02x} {:02x}{}", i, w[0], w[1], w[2], w[3], marker);
    }
    let delta_k8 = extract_round8_subkey_diff(&delta_w);
    println!("\nTERM: Round 8 Subkey Differential Extraction (ΔK₈)");
    println!("ΔW[32..35] -> {:02x?}", delta_k8);
    println!("Active Expansion S-Boxes: {}", active_sboxes);
}
// Expected trace (deterministic):
// ΔW[00]=01 00 00 00 ... ΔW[32]=e9 bf 23 e0 [SubWord] ... ΔK8=[e9,bf,23,e0,fa,1b,df,94,e7,ed,7e,a1,84,5e,c5,7a] Active=19
