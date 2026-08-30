pragma circom 2.1.6;

/*
 * Field-valued square-predicate projector.
 *
 * For every static coordinate i, the circuit emits in[i] exactly when
 * i^2 == publicTarget in the Circom scalar field, and emits zero otherwise.
 * The source-level generic multiplicative budget is four relations per
 * coordinate; the compiled artifact is authoritative for the optimized count.
 */

template IsZero() {
    signal input in;
    signal output out;
    signal inv;

    // Witness hint; the two constraints below bind the witness algebraically.
    inv <-- in != 0 ? 1 / in : 0;

    out <== 1 - in * inv;
    in * out === 0;
}

template SquareEqualsTarget() {
    signal input index;
    signal input publicTarget;
    signal output isValid;

    signal square;
    signal delta;

    square <== index * index;
    delta <== square - publicTarget;

    component zero = IsZero();
    zero.in <== delta;
    isValid <== zero.out;
}

template ConditionalProjector() {
    signal input in;
    signal input isValid;
    signal output out;

    out <== in * isValid;
}

template SquareProjectorVector(N) {
    signal input in[N];
    signal input public publicTarget;
    signal output out[N];

    component checks[N];
    component gates[N];

    for (var i = 0; i < N; i++) {
        checks[i] = SquareEqualsTarget();
        checks[i].index <== i;
        checks[i].publicTarget <== publicTarget;

        gates[i] = ConditionalProjector();
        gates[i].in <== in[i];
        gates[i].isValid <== checks[i].isValid;

        out[i] <== gates[i].out;
    }
}

component main = SquareProjectorVector(16);
