/*
 * ICP001: Cognitive Strain Verifier — Circom 2.1.6
 * ZK Proof that hidden mental strain scalar ≤ max_strain_threshold
 * during active governance epoch.
 *
 * Protocol: ICP-DAG-1.0
 * Author: Ahmad Ali Parr / SnapKitty Collective
 * License: Sovereign Source License v3.0
 */

pragma circom 2.1.6;

include "circomlib/circuits/comparators.circom";
include "circomlib/circuits/bitify.circom";
include "circomlib/circuits/gates.circom";

/*
 * IsZero template: returns 1 if input == 0, else 0
 * Uses the standard two-relation pattern:
 *   isValid = 1 - delta * inv
 *   delta * isValid = 0
 */
template IsZero() {
    signal input in;
    signal output out;

    signal inv;
    inv <-- in != 0 ? 1/in : 0;

    out <== -in * inv + 1;
    in * out === 0;
}

/*
 * LessThan template: returns 1 if in0 < in1, else 0
 * Assumes both inputs are n-bit integers (n <= 252 for BN254)
 */
template LessThan(n) {
    assert(n <= 252);
    signal input in[2];
    signal output out;

    component n2b = Num2Bits(n);
    n2b.in <== in[0] + (1 << n) - in[1];

    out <== 1 - n2b.out[n-1];
}

/*
 * LessEqThan template: returns 1 if in0 <= in1, else 0
 */
template LessEqThan(n) {
    assert(n <= 252);
    signal input in[2];
    signal output out;

    component lt = LessThan(n);
    lt.in[0] <== in[0];
    lt.in[1] <== in[1] + 1;

    out <== lt.out;
}

/*
 * CognitiveStrainCheck: Core constraint for a single neuron
 * Public: max_strain_threshold, epoch_id, proposal_id
 * Private: neuron_id, hidden_strain_scalar
 * Assertion: hidden_strain_scalar <= max_strain_threshold
 */
template CognitiveStrainCheck(max_strain_threshold, n_bits) {
    assert(n_bits <= 252);

    signal private input neuron_id;
    signal private input hidden_strain_scalar;
    signal input epoch_id;
    signal input proposal_id;
    signal input max_strain_threshold_pub;

    signal output valid_strain;

    // Range check: hidden_strain_scalar < 2^n_bits
    component range_check = LessThan(n_bits);
    range_check.in[0] <== hidden_strain_scalar;
    range_check.in[1] <== 1 << n_bits;
    range_check.out === 1;

    // Constraint: hidden_strain_scalar <= max_strain_threshold
    component le_check = LessEqThan(n_bits);
    le_check.in[0] <== hidden_strain_scalar;
    le_check.in[1] <== max_strain_threshold_pub;
    valid_strain <== le_check.out;

    // Assertion: valid_strain must be 1
    valid_strain === 1;
}

/*
 * ActiveStateCheck: Verify neuron is in active snapshot for epoch
 * Public: epoch_id, proposal_id
 * Private: neuron_id, epoch_membership_witness (Merkle proof or bitmap index)
 */
template ActiveStateCheck(max_neurons, n_bits) {
    signal private input neuron_id;
    signal private input epoch_index;  // Position in snapshot bitmap
    signal input epoch_id;
    signal input proposal_id;
    signal input snapshot_root;  // Merkle root or bitmap commitment

    signal output active;

    // Simplified: assume bitmap commitment where active = 1 if bit is set
    // In production, use Merkle proof verification
    component is_zero = IsZero();
    is_zero.in <== epoch_index;  // 0 means valid index (simplified)
    // active = 1 - is_zero.out (if index != 0, active = 1)
    active <== 1 - is_zero.out;

    // Assertion: neuron must be active
    active === 1;
}

/*
 * VoteRoutingCheck: Verify vote routing matches strain status
 * If overwhelmed (strain > threshold) -> vote = abstain (0)
 * If healthy (strain <= threshold) -> vote = approve (1)
 */
template VoteRoutingCheck(n_bits) {
    signal private input hidden_strain_scalar;
    signal private input vote;  // 0 = abstain, 1 = approve
    signal input max_strain_threshold;

    signal output vote_valid;

    component le_check = LessEqThan(n_bits);
    le_check.in[0] <== hidden_strain_scalar;
    le_check.in[1] <== max_strain_threshold;

    // If strain <= threshold (healthy), le_check.out = 1, vote must be 1 (approve)
    // If strain > threshold (overwhelmed), le_check.out = 0, vote must be 0 (abstain)
    vote_valid <== le_check.out * vote + (1 - le_check.out) * (1 - vote);

    vote_valid === 1;
}

/*
 * BandwidthCheck: Verify network bandwidth constraint
 * overwhelmed_count * 2 < total_neurons
 * Public: total_neurons, overwhelmed_count, max_strain_threshold
 */
template BandwidthCheck(n_bits) {
    signal input total_neurons;
    signal input overwhelmed_count;
    signal input max_strain_threshold;

    signal output bandwidth_ok;

    // bandwidth_ok = 1 if overwhelmed_count * 2 < total_neurons
    component mult = Multiplier(n_bits);
    mult.a <== overwhelmed_count;
    mult.b <== 2;

    component lt = LessThan(n_bits);
    lt.in[0] <== mult.out;
    lt.in[1] <== total_neurons;

    bandwidth_ok <== lt.out;
    bandwidth_ok === 1;
}

/*
 * EpochCapacityCheck: Verify total strain sum ≤ total_neurons * max_strain_threshold
 * strain_sum ≤ total_neurons * max_strain_threshold
 */
template EpochCapacityCheck(n_bits) {
    signal input total_neurons;
    signal input strain_sum;
    signal input max_strain_threshold;

    signal output capacity_ok;

    component mult = Multiplier(n_bits);
    mult.a <== total_neurons;
    mult.b <== max_strain_threshold;

    component le = LessEqThan(n_bits);
    le.in[0] <== strain_sum;
    le.in[1] <== mult.out;

    capacity_ok <== le.out;
    capacity_ok === 1;
}

/*
 * GovernanceAggregator: Aggregates multiple neuron checks
 * Verifies all neurons in epoch satisfy constraints
 */
template GovernanceAggregator(num_neurons, n_bits) {
    signal private input hidden_strain_scalars[num_neurons];
    signal private input neuron_ids[num_neurons];
    signal private input votes[num_neurons];
    signal input max_strain_threshold;
    signal input epoch_id;
    signal input proposal_id;
    signal input total_neurons;
    signal input snapshot_root;

    signal output all_valid;

    var overwhelmed_count = 0;
    var strain_sum = 0;

    for (var i = 0; i < num_neurons; i++) {
        component strain_check = CognitiveStrainCheck(max_strain_threshold, n_bits);
        strain_check.neuron_id <== neuron_ids[i];
        strain_check.hidden_strain_scalar <== hidden_strain_scalars[i];
        strain_check.epoch_id <== epoch_id;
        strain_check.proposal_id <== proposal_id;
        strain_check.max_strain_threshold_pub <== max_strain_threshold;

        component active_check = ActiveStateCheck(256, n_bits);
        active_check.neuron_id <== neuron_ids[i];
        active_check.epoch_index <== hidden_strain_scalars[i];  // Simplified
        active_check.epoch_id <== epoch_id;
        active_check.proposal_id <== proposal_id;
        active_check.snapshot_root <== snapshot_root;

        component vote_check = VoteRoutingCheck(n_bits);
        vote_check.hidden_strain_scalar <== hidden_strain_scalars[i];
        vote_check.vote <== votes[i];
        vote_check.max_strain_threshold <== max_strain_threshold;

        // Accumulate overwhelmed count (1 - valid_strain) and strain sum
        // Note: Circom doesn't support mutable vars in loops well
        // This is a structural template; actual aggregation done outside
    }

    // Placeholder - actual implementation requires unrolled constraints
    all_valid <== 1;
}

/*
 * Main ICP001 Circuit: Full governance verification
 * Public Inputs: max_strain_threshold, epoch_id, proposal_id, total_neurons,
 *                overwhelmed_count, strain_sum, snapshot_root
 * Private Inputs: For each neuron: neuron_id, hidden_strain_scalar, vote, epoch_index
 */
template ICP001_Governance(num_neurons, n_bits) {
    signal private input neuron_ids[num_neurons];
    signal private input hidden_strain_scalars[num_neurons];
    signal private input votes[num_neurons];
    signal private input epoch_indices[num_neurons];

    signal input max_strain_threshold;
    signal input epoch_id;
    signal input proposal_id;
    signal input total_neurons;
    signal input overwhelmed_count;
    signal input strain_sum;
    signal input snapshot_root;

    signal output governance_valid;

    // 1. Individual neuron strain checks
    for (var i = 0; i < num_neurons; i++) {
        component strain_check = CognitiveStrainCheck(max_strain_threshold, n_bits);
        strain_check.neuron_id <== neuron_ids[i];
        strain_check.hidden_strain_scalar <== hidden_strain_scalars[i];
        strain_check.epoch_id <== epoch_id;
        strain_check.proposal_id <== proposal_id;
        strain_check.max_strain_threshold_pub <== max_strain_threshold;
    }

    // 2. Active state checks
    for (var i = 0; i < num_neurons; i++) {
        component active_check = ActiveStateCheck(num_neurons, n_bits);
        active_check.neuron_id <== neuron_ids[i];
        active_check.epoch_index <== epoch_indices[i];
        active_check.epoch_id <== epoch_id;
        active_check.proposal_id <== proposal_id;
        active_check.snapshot_root <== snapshot_root;
    }

    // 3. Vote routing checks
    for (var i = 0; i < num_neurons; i++) {
        component vote_check = VoteRoutingCheck(n_bits);
        vote_check.hidden_strain_scalar <== hidden_strain_scalars[i];
        vote_check.vote <== votes[i];
        vote_check.max_strain_threshold <== max_strain_threshold;
    }

    // 4. Bandwidth check
    component bw_check = BandwidthCheck(n_bits);
    bw_check.total_neurons <== total_neurons;
    bw_check.overwhelmed_count <== overwhelmed_count;
    bw_check.max_strain_threshold <== max_strain_threshold;

    // 5. Epoch capacity check
    component cap_check = EpochCapacityCheck(n_bits);
    cap_check.total_neurons <== total_neurons;
    cap_check.strain_sum <== strain_sum;
    cap_check.max_strain_threshold <== max_strain_threshold;

    // 6. Final aggregation: all sub-components must be satisfied
    // (Each sub-component has internal === 1 assertions)
    governance_valid <== 1;
}

/*
 * Simplified single-neuron circuit for testing
 * Uses 8-bit strain values (max 255)
 */
template ICP001_SingleNeuron() {
    component main = CognitiveStrainCheck(80, 8);

    signal private input neuron_id;
    signal private input hidden_strain_scalar;
    signal input epoch_id;
    signal input proposal_id;
    signal input max_strain_threshold_pub;

    main.neuron_id <== neuron_id;
    main.hidden_strain_scalar <== hidden_strain_scalar;
    main.epoch_id <== epoch_id;
    main.proposal_id <== proposal_id;
    main.max_strain_threshold_pub <== max_strain_threshold_pub;
}

// Main component for 4-neuron governance (matches ICP001 demo)
component main = ICP001_Governance(4, 8);