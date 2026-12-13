/*
 * MIA system model, part 5 of 6: behaviour.
 *
 * Five behaviours, in the order of how far they are built:
 *   ChatExchange     built      one message, one answer, expression, voice, log
 *   MiaActivity      built      the activity shown in the status line
 *   LookupRun        built      quick fact check with sources
 *   LiteratureReviewRun partly  stages R0 to R8 of REQUIREMENTS_RESEARCH; the slice rule (ReviewRunStates) is
 *                               built as Budget.extend, the stages themselves are proposed
 *   Consolidation    proposed   "dreaming" as target design (today: summary of the history)
 *   EditorWriteStates, SaveArrangementPress, KeepThenArrangement, CopyFromForm, LiveStoreWrite  proposed
 *                               G-V4.EDITPLUS: the read-only switch with "Try again", the arrangement save around an editing
 *                               session, the copy form and the backend's write path to the live store and the copy
 *   ReplayPartStates, PlaybackStep  proposed  G-V4.REPLAY: the replay part of the graph app and one step of a playback
 *   ReviewContextRoute            proposed  G-V4.REVIEWCTX: the reads before a model step of a review or research pipeline, with the registry's failure paths
 *
 * Actions describe the order of steps, not their implementation. Loops (the repair round of the lookup, the
 * rounds of an agent session) are stated in the docs of the steps, because the number of rounds is behaviour
 * of the orchestrator and is recorded in the log, not fixed in the graph (REQUIREMENTS_CORE PG12).
 */
package MIA_Behavior {
    private import ScalarValues::*;
    private import MIA_Architecture::*;

    // ---------------------------------------------------------------- items

    item def Question { attribute text : String; }
    item def Claim { attribute text : String; }
    item def Passage { attribute quote : String; attribute source : String; attribute anchorFound : Boolean; }
    item def Answer { attribute text : String; attribute status : String; }   // answered or unknown
    item def ResearchQuestion {
        attribute text : String;
        attribute cutOffDate : String[0..1];
    }
    item def Budget {
        attribute sliceSeconds : Real;
        attribute maxCalls : Integer;
        attribute maxTokens : Integer;
        attribute maxApiRequests : Integer;
    }
    item def ReviewReport {
        attribute answerabilityPercent : Real;
        attribute isIntermediate : Boolean;
    }
    item def Recommendation { attribute continueRun : Boolean; attribute reason : String; }

    // signals for the state machines
    item def MessageReceived;
    item def FirstTextArrived;
    item def AnswerFinished;
    item def SpeechEnded;
    item def DreamRequested;
    item def DreamFinished;
    item def ModelUnreachable;
    item def ModelReachable;
    item def LimitReached;
    item def SufficiencyReached;
    item def OwnerContinues;
    item def OwnerStops;
    // G-V4.EDITPLUS: what route 1 and 2 report to the graph app, the owner's actions and the answers of the write routes
    // (names kept apart from REPLAY's EditStarted, EditEnded, RouteFailed, so both sides merge without a clash)
    item def AccountIsNotOwner;
    item def LiveStoreAnswers;
    item def LiveStoreSilent;
    item def EditSessionStarted;
    item def EditSessionEnded;
    item def WriteAnsweredUnreachable;
    item def TryAgainPressed;
    item def StoreRouteFailed;
    // G-V4.REPLAY: the owner's actions in the replay part of the graph app, and what the routes or the editor report
    item def ReplayStartChosen;
    item def ReplayStepChosen;
    item def ReplayEndChosen;
    item def CompareChosen;
    item def OtherVersionChosen;
    item def EditStarted;
    item def EditEnded;
    item def RouteFailed;

    // ---------------------------------------------------------------- chat exchange

    action def ChatExchange {
        doc /* From a typed message to a shown, spoken and logged answer. The socket handler acknowledges at once;
               everything below runs in a background task, one exchange at a time. */
        in item userMessage : ChatMessage;
        out item answer : ChatMessage;

        action validate {
            doc /* Length, control characters, rate limit; commands are recognised on the server. */
        }
        action enqueue {
            doc /* One place in the queue while MIA is busy; otherwise refused with a hint. */
        }
        action assemblePrompt {
            doc /* Persona, memory, recent turns; target: retrieved memories and lessons within the token budget. */
        }
        action streamAnswer {
            doc /* Tokens from the model server, deltas to all devices (at most about 20 per second). A stop request
                   ends it and keeps the text received so far. */
        }
        action splitEmotion {
            doc /* The emotion keyword is cut out of the text; a missing one is repaired, not scolded (target). */
        }
        action expressCharacter {
            doc /* Preset and gesture for the emotion, mood line from the mood tracker. */
        }
        action speakAnswer {
            doc /* Filtered text, sentence by sentence; voice clip for the expression. */
        }
        action recordMessage {
            doc /* Chat log (visible messages) and run log (events); memory gets the exchange. */
        }

        first start;
        then validate;
        then enqueue;
        then assemblePrompt;
        then streamAnswer;
        then splitEmotion;
        then expressCharacter;
        then speakAnswer;
        then recordMessage;
        then done;
    }

    // ---------------------------------------------------------------- lookup

    action def LookupRun {
        doc /* Quick fact check (formerly "research"). Nothing starts a web search except the owner's command.
               The cheap first try comes first; a gap round (at most two) is requested only for unmet targets. */
        in item question : Question;
        out item result : Answer;

        action understand {
            doc /* Rewrite the question; decide whether search is needed at all. */
        }
        action plan {
            doc /* Router in code: compound questions get a typed plan, others the cheap try; plan checks in code. */
        }
        action search {
            doc /* SearXNG with DuckDuckGo fallback; results merged and ranked; every query logged. */
        }
        action fetch {
            doc /* Page text cleaned in code; private addresses blocked; injection signals flagged. */
        }
        action extract {
            doc /* Passages copied verbatim; code checks that each quote occurs in its page. */
        }
        action synthesise {
            doc /* Answer in the user's language from extracted passages only, with numbered sources. */
        }
        action verifyClaims {
            doc /* Hard checks first; a style only for open claims; the verifier sees claim and passage only. */
        }
        action repair {
            doc /* Unsupported claims removed or marked unverified; a contradiction may trigger one more search round. */
        }
        action report {
            doc /* Answer, sources with quotes, an honesty line, the status block. */
        }

        first start;
        then understand;
        then plan;
        then search;
        then fetch;
        then extract;
        then synthesise;
        then verifyClaims;
        then repair;
        then report;
        then done;
    }

    // ---------------------------------------------------------------- literature review

    action def LiteratureReviewRun {
        doc /* Stages R0 to R8 of REQUIREMENTS_RESEARCH, under a budget in slices (see ReviewRunStates). Every stage
               writes typed events; every model call sees a view of the context graph that fits its token budget. */
        in item question : ResearchQuestion;
        in item budget : Budget;
        out item report : ReviewReport;

        action intake {
            doc /* R0: question, date cut-off, budget; one clarifying question if the question is ambiguous. */
        }
        action analyse {
            doc /* R1: system analyser: structure, sub-questions, fields from the field graph, inclusion criteria,
                   targets a check can test. */
        }
        action components {
            doc /* R2: component determiner: experts, keyword sets per expert, merged and normalised by code. */
        }
        action acquire {
            doc /* R3: scholarly APIs and web search; de-duplicate; metadata incl. retraction status; cut-off applied. */
        }
        action screenAbstracts {
            doc /* R4 stage 1: abstract and conclusion, several votes, recall-oriented, borderline goes on. */
        }
        action screenPieces {
            doc /* R4 stage 2: full text (open access) cut into pieces by code; relevant pieces extracted verbatim
                   with an anchor check. */
        }
        action weigh {
            doc /* R5: source trust, study design, recency; one weight per finding, computed by code. */
        }
        action synthesise {
            doc /* R6: findings per sub-question, conflicts, open slots; gap check; one citation step. */
        }
        action judge {
            doc /* R7: answerability per sub-question and overall, computed by code from anchored evidence. */
        }
        action compose {
            doc /* R8: report: method with PRISMA-like counts, sources table, findings, conflicts, limits, gaps. */
        }

        first start;
        then intake;
        then analyse;
        then components;
        then acquire;
        then screenAbstracts;
        then screenPieces;
        then weigh;
        then synthesise;
        then judge;
        then compose;
        then done;
    }

    /* The slice discipline of RV30a around the stages above. The orchestrator is code; the recommendation comes
       from what the last slice achieved (new relevant sources kept, new anchored findings, open slots closed). */
    state def ReviewRunStates {
        entry; then running;

        state running;
        state intermediateReport {
            doc /* Report so far, with a recommendation (continue or stop, and why). Nothing continues by itself. */
        }
        state finished;

        transition first running accept LimitReached then intermediateReport;
        transition first running accept SufficiencyReached then finished;
        transition first running accept OwnerStops then finished;
        transition first intermediateReport accept OwnerContinues then running;
        transition first intermediateReport accept OwnerStops then finished;
    }

    // ---------------------------------------------------------------- consolidation

    action def Consolidation {
        doc /* Target design of "dreaming" (REQUIREMENTS_CORE MM2, proposed). Today MIA summarises the whole history,
               summarises the summaries and starts a new history; that is the baseline this must beat. */
        in item episodesSinceLastRun;
        out item digest;

        action selectEpisodes;
        action extractCandidates {
            doc /* Facts, preferences, commitments as structured records with source message ids. */
        }
        action verifyAgainstSource {
            doc /* A candidate must be supported by its source message; web or file text never becomes a fact about the owner. */
        }
        action mergeRecords {
            doc /* Add, update, contradict (keep both, mark the older one) or no-op. */
        }
        action summariseTopics {
            doc /* Summaries that link back to their sources: an index into the episodes, not a replacement. */
        }
        action decay;
        action writeDigest {
            doc /* "What I took from today", which the owner can correct. */
        }

        first start;
        then selectEpisodes;
        then extractCandidates;
        then verifyAgainstSource;
        then mergeRecords;
        then summariseTopics;
        then decay;
        then writeDigest;
        then done;
    }

    // ---------------------------------------------------------------- writes of the graph app (G-V4.EDITPLUS)

    /* What the owner may change in the graph app (GraphApp.readOnlyNotice, arrangementSave, copyForm; HR-009, D-471 (3), D-791,
       D-795). Read-only follows from route 1 `me.owner` and route 2 `store.live_reachable` only; nothing asks route 2 in the
       background, only "Try again" does (REQ-GA-156). */
    state def EditorWriteStates {
        entry; then opening;

        state opening {
            doc /* Routes 1 and 2 read when the page opens. */
        }
        state notOwner {
            doc /* Another account: no Edit, Restore, "Save arrangement" or copy form, the edit state `read-only`; it stays so
                   (REQ-GA-086, 140, 146, 017). */
        }
        state changeable {
            doc /* The owner and the live store answers: Edit and Restore as EDIT offers them, "Save arrangement" on the current
                   version (REQ-GA-140, 144, 145), the copy form for a selected step of a stored version (REQ-GA-146). */
        }
        state editing {
            doc /* An editing session runs: "Save arrangement" still offered, no copy form (REQ-GA-140, 146); Keep is
                   KeepThenArrangement. */
        }
        state readOnly {
            doc /* Route 2 answers `live_reachable: false`, or a write outside a session answered 503: the graph shown, no Edit,
                   Restore, "Save arrangement" or copy form, the edit state `read-only`, the reason and "Try again" in the band
                   (REQ-GA-153, 154, 017). */
        }
        state readOnlyKeepingWork {
            doc /* A write during an editing session answered 503 `store_unreachable`: as readOnly, and the working copy and the
                   drawn places kept, no further write sent (REQ-GA-155). */
        }
        state askingStore {
            doc /* "Try again" pressed: exactly one route 2 request (REQ-GA-156). */
        }
        state askingStoreKeepingWork {
            doc /* "Try again" pressed while the working copy is kept: exactly one route 2 request (REQ-GA-156). */
        }

        transition first opening accept AccountIsNotOwner then notOwner;
        transition first opening accept LiveStoreAnswers then changeable;
        transition first opening accept LiveStoreSilent then readOnly;
        transition first changeable accept EditSessionStarted then editing;
        transition first changeable accept WriteAnsweredUnreachable then readOnly;
        transition first editing accept EditSessionEnded then changeable;
        transition first editing accept WriteAnsweredUnreachable then readOnlyKeepingWork;
        transition first readOnly accept TryAgainPressed then askingStore;
        transition first askingStore accept LiveStoreAnswers then changeable;
        transition first askingStore accept LiveStoreSilent then readOnly;          // the try and its time added to the notice (REQ-GA-159)
        transition first askingStore accept StoreRouteFailed then readOnly;         // route 2 itself fails: one band line (REQ-GA-045)
        transition first readOnlyKeepingWork accept TryAgainPressed then askingStoreKeepingWork;
        transition first askingStoreKeepingWork accept LiveStoreAnswers then editing;   // Keep offered for the kept working copy
        transition first askingStoreKeepingWork accept LiveStoreSilent then readOnlyKeepingWork;
        transition first askingStoreKeepingWork accept StoreRouteFailed then readOnlyKeepingWork;
    }

    /* The owner presses "Save arrangement" (GraphApp.arrangementSave; HR-001, D-788). */
    action def SaveArrangementPress {
        attribute saved : Boolean;
        attribute storeUnreachable : Boolean;

        action sendPlaces {
            doc /* One route 11 request with the places of all drawn steps (REQ-GA-141). */
        }
        action saySaved {
            doc /* "Arrangement saved: n places." in one band line, n route 11's `saved` (REQ-GA-142); with a copy set and
                   `copy: "behind"` the band says it as REQ-GA-157. */
        }
        action goReadOnly {
            doc /* 503 `store_unreachable`: the places stay as drawn, the page read-only with its reason (REQ-GA-155). */
        }
        action nameFailure {
            doc /* Any other failure, or no answer: "The arrangement could not be saved" and the reason, the places stay (REQ-GA-045). */
        }

        first start;
        then sendPlaces;
        then decide answer;
            if saved then saySaved;
            else notSaved;
        decide notSaved;
            if storeUnreachable then goReadOnly;
            else nameFailure;
        first saySaved then done;
        first goReadOnly then done;
        first nameFailure then done;
    }

    /* Keep with the one arrangement save after it (GraphApp.editorCore and arrangementSave; HR-002, D-789). */
    action def KeepThenArrangement {
        attribute kept : Boolean;
        attribute storeUnreachable : Boolean;
        attribute copyBehind : Boolean;
        attribute arrangementSaved : Boolean;

        action sendKeep {
            doc /* Route 9 with expected_version and the entries (EDIT's Keep). */
        }
        action nameKeepRefusal {
            doc /* 409 `version_conflict` or a 422 refusal as EDIT names it, the working copy intact; no route 11 request (REQ-GA-143). */
        }
        action goReadOnlyKeepingWork {
            doc /* 503 `store_unreachable`: working copy and places kept, read-only with its reason (REQ-GA-155). */
        }
        action sayBehind {
            doc /* `copy: "behind"`: "Kept in the live store as version n; MIA's copy gets it at the next sync." (REQ-GA-157). */
        }
        action sayKept {
            doc /* EDIT's message for a kept version. */
        }
        action savePlacesOnce {
            doc /* Exactly one route 11 request after route 9 answered, with the places of all drawn steps of the kept version
                   (REQ-GA-143). */
        }
        action nameArrangementFailure {
            doc /* Route 11 fails: one band line naming it and the reason (REQ-GA-045); the version stays kept. */
        }

        first start;
        then sendKeep;
        then decide keepAnswer;
            if kept then copyState;
            else notKept;
        decide notKept;
            if storeUnreachable then goReadOnlyKeepingWork;
            else nameKeepRefusal;
        first goReadOnlyKeepingWork then done;
        first nameKeepRefusal then done;
        decide copyState;
            if copyBehind then sayBehind;
            else sayKept;
        first sayBehind then savePlacesOnce;
        first sayKept then savePlacesOnce;
        first savePlacesOnce then arrangementAnswer;
        decide arrangementAnswer;
            if arrangementSaved then done;
            else nameArrangementFailure;
        first nameArrangementFailure then done;
    }

    /* The owner confirms the copy form (GraphApp.copyForm; HR-004, HR-006, D-790, D-799). */
    action def CopyFromForm {
        attribute targetChosen : Boolean;
        attribute copied : Boolean;
        attribute refused : Boolean;
        attribute storeUnreachable : Boolean;

        action sendCopy {
            doc /* One route 14 request with step, target, name and the shown version (REQ-GA-149). */
        }
        action sayCopied {
            doc /* One band line naming the step, the target, the copy's name and the target's new version; the source graph stays
                   shown (REQ-GA-150); `copy: "behind"` said as REQ-GA-157. */
        }
        action nameRefusal {
            doc /* 409 or 422: the refusal in words in the form, the chosen target and the typed name kept (REQ-GA-151). */
        }
        action goReadOnly {
            doc /* 503 `store_unreachable`: read-only with its reason (REQ-GA-155, 153). */
        }
        action nameFailure {
            doc /* Any other failure, or no answer: one band line (REQ-GA-045). */
        }

        first start;
        then decide targetCheck;
            if targetChosen then sendCopy;
            else done;                         // the button inactive, nothing sent (REQ-GA-149)
        first sendCopy then copyAnswer;
        decide copyAnswer;
            if copied then sayCopied;
            else notCopied;
        decide notCopied;
            if refused then nameRefusal;
            else failed;
        decide failed;
            if storeUnreachable then goReadOnly;
            else nameFailure;
        first sayCopied then done;
        first nameRefusal then done;
        first goReadOnly then done;
        first nameFailure then done;
    }

    /* A write route of IF-104 v3 (9, 10, 11, 14) in the backend (WebApplication.liveStoreWrites; HR-007, HR-008, D-787, D-794). */
    action def LiveStoreWrite {
        attribute liveReachable : Boolean;
        attribute refused : Boolean;
        attribute copySet : Boolean;
        attribute moveRan : Boolean;

        action answerUnreachable {
            doc /* 503 `store_unreachable`, neither store written (REQ-API-104; without a copy REQ-API-050). */
        }
        action checkRequest {
            doc /* Session, `Origin`, owner, the kind guard first, the body, the rules and route 8's record check (REQ-API-096 to 100). */
        }
        action answerRefusal {
            doc /* The refusal's status and signal, no version written (REQ-API-098, 099, 100). */
        }
        action writeLive {
            doc /* The write in the live store, none to the copy directly (REQ-API-066 as changed). */
        }
        action answerWithoutKey {
            doc /* No copy set: the answer as IF-104 v3 has it, no key `copy` (REQ-API-103). */
        }
        action moveIntoCopy {
            doc /* `move_graph` of N-3.1 for the written graph under the copy's lock (REQ-API-102). */
        }
        action answerMoved {
            doc /* The answer with `copy: "moved"`; the copy shows the written version (REQ-API-102). */
        }
        action answerBehind {
            doc /* The write stands in the live store; the answer with `copy: "behind"`, one log line naming the graph and why; the
                   next sync carries it (REQ-API-103). */
        }

        first start;
        then decide reachable;
            if liveReachable then checkRequest;
            else answerUnreachable;
        first answerUnreachable then done;
        first checkRequest then refusalCheck;
        decide refusalCheck;
            if refused then answerRefusal;
            else writeLive;
        first answerRefusal then done;
        first writeLive then copyCheck;
        decide copyCheck;
            if copySet then moveIntoCopy;
            else answerWithoutKey;
        first answerWithoutKey then done;
        first moveIntoCopy then moveCheck;
        decide moveCheck;
            if moveRan then answerMoved;
            else answerBehind;
        first answerMoved then done;
        first answerBehind then done;
    }

    // ---------------------------------------------------------------- replay part of the graph app (G-V4.REPLAY)

    /* The replay part of the history row (GraphApp.changeList, playback, comparison). Everything is computed in the page from
       routes 4, 5 and 7 (D-691); no state writes anything (REQ-GA-126). */
    state def ReplayPartStates {
        entry; then showingRecord;

        state showingRecord {
            doc /* The record of the shown version listed (REQ-GA-091 to 096); From and To start with its own record (REQ-GA-103);
                   Start and Compare offered. */
        }
        state playing {
            doc /* The states of the span From -> To, one step (an entry or a jump) at a time; no Back at the start, no Forward at the end;
                   the current step highlighted (REQ-GA-097 to 101, 104 to 111, 119). Each Forward is one PlaybackStep. */
        }
        state comparing {
            doc /* The net difference of From and To listed and marked on one picture, or "do not differ" (REQ-GA-113 to 117). */
        }
        state editing {
            doc /* An editing session runs: Start and Compare disabled until Keep or Discard (REQ-GA-127, D-705). */
        }
        state notLoaded {
            doc /* Route 4, 5 or 7 failed: the failure and its reason said, the picture shown before stays, no step offered (REQ-GA-112). */
        }

        transition first showingRecord accept ReplayStartChosen then playing;
        transition first showingRecord accept CompareChosen then comparing;
        transition first showingRecord accept EditStarted then editing;
        transition first showingRecord accept RouteFailed then notLoaded;
        transition first playing accept ReplayStepChosen then playing;
        transition first playing accept ReplayEndChosen then showingRecord;
        transition first playing accept OtherVersionChosen then showingRecord;
        transition first playing accept RouteFailed then notLoaded;
        transition first comparing accept ReplayStartChosen then playing;
        transition first comparing accept OtherVersionChosen then showingRecord;
        transition first comparing accept RouteFailed then notLoaded;
        transition first editing accept EditEnded then showingRecord;
        transition first notLoaded accept OtherVersionChosen then showingRecord;
    }

    /* One Forward of a playback (HR-001 to HR-003, D-697). Back returns to the state before, it never plays again (REQ-GA-098, 107). */
    action def PlaybackStep {
        attribute isJumpRecord : Boolean;
        attribute fits : Boolean;
        attribute atBoundary : Boolean;
        attribute identical : Boolean;

        action jumpToKept {
            doc /* Replace the played graph by the kept content of the version, named with its kind and versions: a restore or a
                   version kept before the record (REQ-GA-106), an entry that does not fit (REQ-GA-109), a boundary that differs (REQ-GA-111). */
        }
        action applyEntry {
            doc /* Apply the entry as apply_change of graph_api_v2.py does; mark the step or connection added, removed or changed, or
                   name the header field (REQ-GA-100, 101, 108). */
        }
        action nameMismatch {
            doc /* Name the version and the entry that does not fit (REQ-GA-109). */
        }
        action checkBoundary {
            doc /* Compare the played graph with the kept version (content as the backend compares) and say identical or not (REQ-GA-110). */
        }
        action sayIdentical;
        action nameDifference {
            doc /* Name the version whose kept content differs (REQ-GA-111). */
        }

        first start;
        then decide recordKind;
            if isJumpRecord then jumpToKept;
            else fitCheck;
        decide fitCheck;
            if fits then applyEntry;
            else nameMismatch;
        first nameMismatch then jumpToKept;
        first jumpToKept then done;
        first applyEntry then boundaryCheck;
        decide boundaryCheck;
            if atBoundary then checkBoundary;
            else done;
        first checkBoundary then identicalCheck;
        decide identicalCheck;
            if identical then sayIdentical;
            else nameDifference;
        first sayIdentical then done;
        first nameDifference then jumpToKept;
    }

    action def ReviewContextRoute {
        attribute registryHasItem : Boolean;

        action readReview {
            doc /* Read ctx.review within its budget; a failed read gives an empty paragraph, the run goes on (REQ-RCX-011). */
        }
        action readRegistry {
            doc /* Read ctx.fields with the question: the item with the most words in common first, ties in the order of the graph (REQ-RCX-008). */
        }
        action chooseBestItem {
            doc /* Take the graph the first item names (REQ-RCX-008); the first item `other` names ctx.none when nothing matches (REQ-RCX-007, 009). */
        }
        action noFieldGraph {
            doc /* The registry is unreadable or holds no confirmed item: the graph is ctx.none, the field paragraph empty (REQ-RCX-010, 034). */
        }
        action readField {
            doc /* Read the chosen graph within its budget; a failed read gives an empty paragraph (REQ-RCX-011). */
        }
        action runModelStep {
            doc /* Fill the two paragraphs under their headings into the prompt and run the step; the record names the graphs read (REQ-RCX-014, 015, 024). */
        }

        first start;
        then readReview;
        first readReview then readRegistry;
        first readRegistry then registryCheck;
        decide registryCheck;
            if registryHasItem then chooseBestItem;
            else noFieldGraph;
        first chooseBestItem then readField;
        first noFieldGraph then readField;
        first readField then runModelStep;
        first runModelStep then done;
    }

    // ---------------------------------------------------------------- activity shown to the user

    state def MiaActivity {
        doc /* The activity of the status line (chat_status.activity). The mood is the emotion of the latest
               message and is kept separately by the mood tracker. */
        entry; then idle;

        state idle;
        state thinking;
        state speaking;
        state dreaming;
        state offline;

        transition first idle accept MessageReceived then thinking;
        transition first thinking accept FirstTextArrived then speaking;
        transition first thinking accept AnswerFinished then idle;
        transition first speaking accept SpeechEnded then idle;
        transition first idle accept DreamRequested then dreaming;
        transition first dreaming accept DreamFinished then idle;
        transition first idle accept ModelUnreachable then offline;
        transition first thinking accept ModelUnreachable then offline;
        transition first offline accept ModelReachable then idle;
    }
}
