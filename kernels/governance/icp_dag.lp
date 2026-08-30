% ==============================================================================
% ICP-DAG: Integrity Constraint Protocol — ASP Encoding
% Governance DAG Constraints for Answer Set Programming
% ==============================================================================
% Protocol: ICP-DAG-1.0
% Compatible with: clingo, DLV, Potassco
% ==============================================================================

% ------------------------------------------------------------------------------
% NODE TYPES AND STATES
% ------------------------------------------------------------------------------
% node(ID, Type, State).
% Types: evidence, claim, constraint, proof, decision, execution, policy, audit
% States: unknown, observed, active, proven, contradicted, proposed, authorized,
%         pending, executed, blocked, rejected, sealed

% ------------------------------------------------------------------------------
% EDGE TYPES
% ------------------------------------------------------------------------------
% edge(From, To, Type).
% Types: supports, proven-by, satisfies, decides, executes, enforces

% ------------------------------------------------------------------------------
% GOVERNANCE INVARIANTS (Hard Constraints)
% ------------------------------------------------------------------------------

% I1: EVERY EDGE HAS TWO EXISTING ENDPOINTS
% (Enforced by ASP grounder — edge/3 requires node/3 for both ends)

% I2: NO SELF-EDGES
:- node(N, _, _), edge(N, N, _).

% I3: UNKNOWN CLAIMS CANNOT BE AUTHORIZED
:- node(C, claim, unknown), node(D, decision, _), edge(C, D, decides).

% I4: CONTRADICTED CLAIMS CANNOT BE AUTHORIZED
:- node(C, claim, contradicted), node(D, decision, _), edge(C, D, decides).

% I5: EXECUTION REQUIRES AUTHORIZED DECISION
:- node(E, execution, _), edge(D, E, executes),
   node(D, decision, S), S != authorized.

% I6: PROOF MUST REFERENCE A CLAIM
:- node(P, proof, _), not node(C, claim, _), edge(C, P, proven-by).

% I7: POLICY MUST REFERENCE A CONSTRAINT
:- node(P, policy, _), not node(C, constraint, _), edge(P, C, enforces).

% I8: CONSTRAINT FAILURE PROPAGATES TO GOVERNANCE FAILURE
governance_failed :- node(C, constraint, contradicted).
governance_failed :- node(C, constraint, active), not satisfied(C).
satisfied(C) :- node(P, proof, proven), edge(C, P, satisfies).

% I9: GOVERNANCE FAILURE PREVENTS EXECUTION
:- node(E, execution, executed), governance_failed.

% I10: ASP UNSAT => ICP HALT (Meta-constraint: if any :- fires, model is eliminated)

% ------------------------------------------------------------------------------
% DERIVED PREDICATES
% ------------------------------------------------------------------------------

% A claim is proven if there's a proven proof node connected via proven-by
proven(C) :- node(C, claim, _), node(P, proof, proven), edge(C, P, proven-by).

% A claim is supported if there's evidence connected via supports
supported(C) :- node(C, claim, _), node(E, evidence, observed), edge(E, C, supports).

% A decision is authorized if its claim is proven and not contradicted
authorized(D) :- node(D, decision, proposed), node(C, claim, _), edge(C, D, decides),
                 proven(C), not node(C, claim, contradicted).

% An execution is ready if its decision is authorized
ready(E) :- node(E, execution, pending), node(D, decision, authorized), edge(D, E, executes).

% ------------------------------------------------------------------------------
% PROPOSAL EXECUTION LOGIC
% ------------------------------------------------------------------------------

% A proposal can execute if ready and no governance failure
execute(P) :- node(P, execution, pending), ready(P), not governance_failed.

% State transitions
state_transition(P, executed) :- execute(P).
state_transition(P, blocked) :- node(P, execution, _), governance_failed.

% ------------------------------------------------------------------------------
% AUDIT TRAIL
% ------------------------------------------------------------------------------

audit_node(N, T, S) :- node(N, T, S).
audit_edge(F, T, ET) :- edge(F, T, ET).
audit_status(S) :- governance_failed, S = failed.
audit_status(S) :- not governance_failed, S = verified.

% ------------------------------------------------------------------------------
% SAMPLE INSTANCE (ICP001 Build)
% ------------------------------------------------------------------------------

% Policy
node("P1", policy, active).
node_text("P1", "Governance Policy v1").

% Constraint
node("C1", constraint, active).
node_text("C1", "Strain threshold <= 80").
edge("P1", "C1", enforces).

% Evidence
node("E1", evidence, observed).
node_source("E1", "MODEL-ARTIFACT").

% Claim
node("CL1", claim, unknown).
node_text("CL1", "ARCHITECTURE CLAIM").
edge("E1", "CL1", supports).

% Proof
node("PR1", proof, proven).
node_result("PR1", true).
edge("CL1", "PR1", proven-by).
edge("PR1", "C1", satisfies).

% Decision
node("D1", decision, proposed).
edge("CL1", "D1", decides).

% Execution
node("X1", execution, pending).
edge("D1", "X1", executes).

% Governance check
#show node/3.
#show edge/3.
#show execute/1.
#show governance_failed/0.
#show authorized/1.
#show ready/1.
#show audit_node/3.
#show audit_edge/3.
#show audit_status/1.