/*
 * G-V4.REVIEWCTX, context view (Explore): the system as one part, the owner, the documents, the web,
 * the stored graphs as an item, and the requirements with their satisfy links. No internal parts.
 */
package ReviewCtxContext {
    item def Document;
    port def DocumentPort { in item flowing : Document; }
    item def ContextGraph;
    port def ContextGraphPort { out item flowing : ContextGraph; }
    item def ReviewResult;
    port def ReviewResultPort { out item flowing : ReviewResult; }
    item def ResearchAnswer;
    port def ResearchAnswerPort { out item flowing : ResearchAnswer; }
    item def RunRecord;
    port def RunRecordPort { out item flowing : RunRecord; }
    item def WebText;
    port def WebTextPort { in item flowing : WebText; }

    part def Owner;
    part def Web;

    requirement def FieldGraphsHeld        { doc /* FR-122 */ }
    requirement def ReviewStepsReadGraph   { doc /* FR-123 */ }
    requirement def ResearchReadsGraph     { doc /* FR-124 */ }
    requirement def ReviewGraphEditable    { doc /* FR-125 */ }
    requirement def RunRecordsGraph        { doc /* FR-126 */ }
    requirement def NoProgramCodeChange    { doc /* FR-127 */ }
    requirement def ConfirmedItemsAsData   { doc /* NFR-031 */ }
    requirement def WithAndWithoutCompare  { doc /* NFR-032 */ }
    requirement def LimitsKept             { doc /* NFR-033 */ }
    requirement def NewContextJoins        { doc /* NFR-035 */ }

    part def ReviewCtxSystem {
        out port graphs : ContextGraphPort;
        out port reviews : ReviewResultPort;
        out port answers : ResearchAnswerPort;
        out port records : RunRecordPort;
        in port documents : DocumentPort;
        in port webText : WebTextPort;

    }

    part context {
        part owner : Owner;
        part web : Web;
        part system : ReviewCtxSystem;
    }

    requirement fr122 : FieldGraphsHeld;
    requirement fr123 : ReviewStepsReadGraph;
    requirement fr124 : ResearchReadsGraph;
    requirement fr125 : ReviewGraphEditable;
    requirement fr126 : RunRecordsGraph;
    requirement fr127 : NoProgramCodeChange;
    requirement nfr031 : ConfirmedItemsAsData;
    requirement nfr032 : WithAndWithoutCompare;
    requirement nfr033 : LimitsKept;
    requirement nfr035 : NewContextJoins;

    satisfy fr122 by context.system;
    satisfy fr123 by context.system;
    satisfy fr124 by context.system;
    satisfy fr125 by context.system;
    satisfy fr126 by context.system;
    satisfy fr127 by context.system;
    satisfy nfr031 by context.system;
    satisfy nfr032 by context.system;
    satisfy nfr033 by context.system;
    satisfy nfr035 by context.system;
}
