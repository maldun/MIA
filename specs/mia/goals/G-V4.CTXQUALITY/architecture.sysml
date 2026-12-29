/*
 * G-V4.CTXQUALITY, context view (Explore): the system as one part, the owner, the sources, the gold review,
 * the graphs, the comparison report and the run record as items, and the requirements with their satisfy links.
 * Untrusted inputs: source documents (TB-source) and review outputs read by the judge (TB-review-output, inside the system).
 * No internal parts.
 */
package CtxQualityContext {
    item def SourceDocument;
    port def SourcePort { in item flowing : SourceDocument; }
    item def GoldReview;
    port def GoldReviewPort { in item flowing : GoldReview; }
    item def OwnerJudgement;
    port def OwnerJudgementPort { in item flowing : OwnerJudgement; }
    item def ContextGraph;
    port def ContextGraphPort { out item flowing : ContextGraph; }
    item def ComparisonReport;
    port def ComparisonReportPort { out item flowing : ComparisonReport; }
    item def RunRecord;
    port def RunRecordPort { out item flowing : RunRecord; }

    part def Owner;

    requirement def CleanText              { doc /* FR-128 */ }
    requirement def ClaimsFromLiteratureLog { doc /* FR-129 */ }
    requirement def WholeDocumentRead      { doc /* FR-130 */ }
    requirement def SpecificTypedProposals { doc /* FR-131 */ }
    requirement def ScoredAndHidden        { doc /* FR-132 */ }
    requirement def NearDuplicatesJoined   { doc /* FR-133 */ }
    requirement def SecondPassContext      { doc /* FR-134 */ }
    requirement def ReviewWithAndWithout   { doc /* FR-135 */ }
    requirement def GoldReviewCompared     { doc /* FR-136 */ }
    requirement def OwnerSamplesJudge      { doc /* FR-137 */ }
    requirement def VersionsCompared       { doc /* FR-138 */ }
    requirement def FiveGraphsRebuilt      { doc /* FR-139 */ }
    requirement def SourceFitShown         { doc /* FR-140 */ }
    requirement def ReviewReachesStudies   { doc /* FR-141 (A-342) */ }
    requirement def LessOwnerEffort        { doc /* NFR-036 */ }
    requirement def TextIsData             { doc /* NFR-037 */ }
    requirement def RepeatableResults      { doc /* NFR-038 */ }
    requirement def HonestMeasure          { doc /* NFR-039 */ }
    requirement def UsableWhileBuilding    { doc /* NFR-040 */ }

    part def CtxQualitySystem {
        in port sources : SourcePort;
        in port goldReviews : GoldReviewPort;
        in port judgements : OwnerJudgementPort;
        out port graphs : ContextGraphPort;
        out port reports : ComparisonReportPort;
        out port records : RunRecordPort;
    }

    part context {
        part owner : Owner;
        part system : CtxQualitySystem;
    }

    requirement fr128 : CleanText;
    requirement fr129 : ClaimsFromLiteratureLog;
    requirement fr130 : WholeDocumentRead;
    requirement fr131 : SpecificTypedProposals;
    requirement fr132 : ScoredAndHidden;
    requirement fr133 : NearDuplicatesJoined;
    requirement fr134 : SecondPassContext;
    requirement fr135 : ReviewWithAndWithout;
    requirement fr136 : GoldReviewCompared;
    requirement fr137 : OwnerSamplesJudge;
    requirement fr138 : VersionsCompared;
    requirement fr139 : FiveGraphsRebuilt;
    requirement fr140 : SourceFitShown;
    requirement fr141 : ReviewReachesStudies;
    requirement nfr036 : LessOwnerEffort;
    requirement nfr037 : TextIsData;
    requirement nfr038 : RepeatableResults;
    requirement nfr039 : HonestMeasure;
    requirement nfr040 : UsableWhileBuilding;

    satisfy fr128 by context.system;
    satisfy fr129 by context.system;
    satisfy fr130 by context.system;
    satisfy fr131 by context.system;
    satisfy fr132 by context.system;
    satisfy fr133 by context.system;
    satisfy fr134 by context.system;
    satisfy fr135 by context.system;
    satisfy fr136 by context.system;
    satisfy fr137 by context.system;
    satisfy fr138 by context.system;
    satisfy fr139 by context.system;
    satisfy fr140 by context.system;
    satisfy fr141 by context.system;
    satisfy nfr036 by context.system;
    satisfy nfr037 by context.system;
    satisfy nfr038 by context.system;
    satisfy nfr039 by context.system;
    satisfy nfr040 by context.system;
}
