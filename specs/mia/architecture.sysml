/*
 * MIA, high-level architecture (Phase 1, specs/mia/high-level-spec.md).
 *
 * One file, six packages, in this order:
 *   MIA_Common        status and verification enums, metadata Implementation and Trace
 *   MIA_Architecture  items, ports, interfaces, MiaSystem with 13 subsystems; leaf parts name their code files
 *   MIA_AgentView     the app agent: model steps, untrusted items, trust boundaries (agent-app conventions, 8)
 *   MIA_Requirements  constraints CON-1..5, functional FR-1..FR-19, non-functional NFR-1..NFR-9
 *   MIA_Allocation    satisfy by the system, allocate to the parts that carry it, verification cases
 *
 * Supplements in specs/mia/model/: MIA_Context.sysml (people, concerns, external systems, context) and
 * MIA_Behavior.sysml (chat exchange, lookup, review, consolidation, activity states). They import from here.
 *
 * Requirement short names are the ids of the HLS. The ids HLR-01..27 of the first draft (docs/fresh-start)
 * are mapped in the table in section 3.5 of the HLS.
 * Not parsed by a SysML tool so far, see specs/mia/KNOWN_RISKS.md.
 */

package MIA_Common {
    private import ScalarValues::*;

    /* How far an element of the model is realised in the code base on 2026-10-24
       (taken from ui/README.md and the commit log, not re-verified by running the tests). */
    enum def ImplementationStatus {
        doc /* built: code and tests exist.
               partly: some of it exists.
               proposed: written down only.
               postponed: decided to wait.
               dropped: decided against. */
        enum built;
        enum partly;
        enum proposed;
        enum postponed;
        enum dropped;
    }

    /* How a requirement is shown to hold. */
    enum def HowVerified {
        enum test;           // automatic test
        enum measurement;    // evaluation harness, with repeats and intervals
        enum inspection;     // reading code, configuration or logs
        enum demonstration;  // manual check, e.g. the phone checklist
    }

    /* Attached to parts: where the element lives in the repository and how far it is built. */
    metadata def Implementation {
        attribute status : ImplementationStatus;
        attribute modules : String[0..*];   // file names relative to the repository root; a name with the prefix MIA-Kokoro: is a file of the core (REPO T-23)
    }

    /* Attached to requirements: where the requirement comes from, how it is verified. */
    metadata def Trace {
        attribute baseline : String[0..*];  // ids in specs/mia/baseline-requirements.md
        attribute verifiedBy : HowVerified[1..*];
    }

    /* Attached to requirements and parts that a feedback item added or changed (dev-workflow conventions, 8). */
    metadata def ChangeSource {
        attribute feedbackId : String;   // FB-xx in specs/mia/feedback/
        attribute iteration : Integer;   // section 8 of the HLS
    }
}

package MIA_Architecture {
    private import ScalarValues::*;
    private import MIA_Common::*;

    // ---------------------------------------------------------------- items that cross interfaces

    item def ChatMessage {
        attribute text : String;
        attribute role : String;             // user, assistant, system
        attribute emotion : String[0..1];    // keyword that selects expression, gesture and mood
    }
    item def ChatStatus {
        attribute busy : Boolean;
        attribute activity : String;         // idle, thinking, speaking, dreaming, offline
        attribute model : String;
        attribute moodText : String;
    }
    item def ExpressionCommand { attribute name : String; }   // preset or gesture to play
    item def SpeechAudio;
    item def ModelRequest;
    item def ModelStream;
    item def SearchQuery { attribute text : String; }
    item def SearchResults;
    item def ScholarQuery { attribute text : String; attribute untilDate : String[0..1]; }   // date cut-off
    item def ScholarRecords;
    item def RunEvent {
        attribute run : String;              // one run id travels with every model call and request
        attribute seq : Integer;
        attribute eventType : String;             // typed vocabulary of REQUIREMENTS_CORE 13d
        attribute actorName : String;
    }

    // ---------------------------------------------------------------- ports and interfaces

    /* Seen from the server side; the browser uses the conjugate. */
    port def ChatPort {
        in item userMessage : ChatMessage;       // chat_send
        out item answer : ChatMessage;           // chat_start, chat_delta, chat_done, chat_message
        out item status : ChatStatus;            // chat_status
    }
    port def ExpressionPort { out item command : ExpressionCommand; }
    port def AudioPort { out item audio : SpeechAudio; }
    port def LlmPort {                            // seen from MIA: requests go out, tokens come in
        out item request : ModelRequest;
        in item tokens : ModelStream;
    }
    port def SearchPort {
        out item query : SearchQuery;
        in item results : SearchResults;
    }
    port def ScholarPort {
        out item query : ScholarQuery;
        in item records : ScholarRecords;
    }
    port def EventSink { in item runEvent : RunEvent; }

    interface def ChatLink {
        end browserSide : ~ChatPort;
        end serverSide : ChatPort;
    }
    interface def ExpressionLink {
        end serverSide : ExpressionPort;
        end characterSide : ~ExpressionPort;
    }
    interface def AudioLink {
        end speechSide : AudioPort;
        end pageSide : ~AudioPort;
    }
    interface def LlmLink {
        end miaSide : LlmPort;
        end serverSide : ~LlmPort;
    }
    interface def SearchLink {
        end miaSide : SearchPort;
        end engineSide : ~SearchPort;
    }
    interface def ScholarLink {
        end miaSide : ScholarPort;
        end providerSide : ~ScholarPort;
    }
    interface def EventLink {
        end sourceSide : ~EventSink;
        end sinkSide : EventSink;
    }
    // IF-104 v2 (A-171, contracts/IF-104-graph-api.md): the graph app's requests and the backend's answers under /api/v2, one origin, one session
    item def GraphApiRequest { attribute route : String; }   // one of the 11 routes; the page sends only GET (REQ-GA-043)
    item def GraphApiAnswer {
        doc /* A graph list, a graph in one version, its versions, arrangement, record of changes, rule report, store or account,
               or a refusal with its reason. Stored names and texts are data for the page, shown as text only (FR-54). */
    }
    port def GraphApiPort {                       // seen from the backend
        in item request : GraphApiRequest;
        out item answer : GraphApiAnswer;
    }
    // G-V4.EDIT, A-210: IF-104 v3 adds routes 12 `kinds`, 13 `toolbox` and 14 `copy-step` on the same link. G-V4.EDITPLUS builds route 14
    // and, by joint amendment (D-673, D-794; drafted as A-270), corrects golden 11 and 12 and adds the answer key `copy` of routes 9, 10, 11, 14
    interface def GraphApiLink {
        end serverSide : GraphApiPort;
        end pageSide : ~GraphApiPort;
    }
    // IF-106 (A-291, contracts/IF-106-builder-routes.md): one build route for the builder's command and the editor's 'Build from file'
    item def BuildRequest { attribute fileName : String; attribute graphId : String; attribute model : String; }
    item def BuildAnswer { doc /* A run id, the state of a build, or its result (IF-107) with the new version of the context graph, or a refusal. */ }
    port def BuildPort {                          // seen from the backend
        in item request : BuildRequest;
        out item answer : BuildAnswer;
    }
    interface def BuildRouteLink {
        end serverSide : BuildPort;
        end clientSide : ~BuildPort;
    }
    // IF-107 (A-291, contracts/IF-107-builder-result.md): the record of a builder run, from the builder's workflow to the build route
    item def BuilderRunRecord { doc /* Proposals with passages, refused proposals with reasons, matches, limit, flag, unmeasured kinds, model and version. */ }
    port def BuilderResultPort { out item record : BuilderRunRecord; }
    interface def BuilderResultLink {
        end builderSide : BuilderResultPort;
        end serverSide : ~BuilderResultPort;
    }

    // ---------------------------------------------------------------- the core MIA-kokoro (G-V4.KOKORO, planned: D-961 to D-966, A-321, A-325)
    // Adopted from specs/mia/goals/G-V4.KOKORO/architecture-preview.sysml (KOKORO_Preview_Cut, D-969) with the IF numbers of the register.
    // One port def per new boundary interface, seen from the provider; the interfaces of today that end up inside the core stay as they are.
    item def KokoroRequest;
    item def KokoroAnswer;
    port def CoreSetupPort         { in item request : KokoroRequest; out item answer : KokoroAnswer; }   // IF-406: an agent's settings in, the core's services out
    port def AgentRegistrationPort { in item request : KokoroRequest; }                                   // IF-407: an agent's tables, functions, scorers, texts
    port def ContextGraphsPort     { in item request : KokoroRequest; out item answer : KokoroAnswer; }   // IF-408: build, confirm, read context graphs
    port def ModelAccessPort       { in item request : KokoroRequest; out item answer : KokoroAnswer; }   // IF-409: profiles as a value, the turn queue
    port def AccessCheckPort       { in item request : KokoroRequest; out item answer : KokoroAnswer; }   // IF-410 v2: provided by the agent, asked by the graph web part
    port def DatabaseServerPort    { in item request : KokoroRequest; out item answer : KokoroAnswer; }   // IF-411: the shared database server, outside every agent (D-971)
    interface def CoreSetupLink   { end provider : CoreSetupPort;   end consumer : ~CoreSetupPort; }
    interface def AgentRegistrationLink { end provider : AgentRegistrationPort; end consumer : ~AgentRegistrationPort; }
    interface def ContextGraphsLink     { end provider : ContextGraphsPort;     end consumer : ~ContextGraphsPort; }
    interface def ModelAccessLink       { end provider : ModelAccessPort;       end consumer : ~ModelAccessPort; }
    interface def AccessCheckLink { end provider : AccessCheckPort; end consumer : ~AccessCheckPort; }

    part def KokoroGraphWebPart {
        doc /* Optional (D-963, FR-120): the graph and build routes and the graph app pages. Takes the agent's access check as one object
               `access` (IF-410 v2) and keeps no accounts, passwords or sessions (REQ-KOK-026 to 030). Today: graph_api_v2.py with MIA's session guard (FOLDER T-17). */
        port accessCheck : ~AccessCheckPort;
    }
    part def KokoroCore {
        doc /* MIA-kokoro: the core that knows nothing of MIA and of her web interface (D-961). The store and its tables, model access,
               workflow management with the edit semantics, execution with toolbox and sandbox, the context-graph builder, the evaluation
               harness and the optional graph web part. Built by one call from an agent's settings (IF-406); agents register their parts (IF-407).
               Today its modules are still woven into MIA's (findings 1 to 9); SEAMS cuts the seams, FOLDER makes the package mia_kokoro, REPO its repository. */
        port setup : CoreSetupPort;
        port registration : AgentRegistrationPort;
        port context : ContextGraphsPort;
        port modelAccess : ModelAccessPort;
        port accessCheck : ~AccessCheckPort;
        port databaseServer : ~DatabaseServerPort;
        part services {
            doc /* The core's services without HTTP (IF-406 Services): store and tables, model access, workflows and graphs with the edit
                   semantics, toolbox and sandbox, runs, context graphs, evaluation. Today spread over N-2.3, N-2.4, N-3, N-4.1 and N-6 (reuse map). */
        }
        part graphWeb : KokoroGraphWebPart;
        bind accessCheck = graphWeb.accessCheck;
    }

    // ---------------------------------------------------------------- the system

    part def ContextGraphBuilder {
        doc /* Target (iteration 2, FR-41, FR-42; node N-6, D-520, A-290, A-291): builds up context graphs from documents the owner
               adds (runs, reviews and web results later, D-381). No container and no page of its own (D-520, D-534): its workflow
               `context.build` and node types (N-6.1) run on the pipeline runner in the backend container; its command (N-6.2) posts files
               to the build route of IF-106, which the editor's 'Build from file' uses too. A build saves the proposals as items marked
               proposed in a new version of the chosen context graph; the owner confirms them in the editor; steps read only items without
               the mark, through the read stage `code.read_context` (TB-context, D-529). */
        port resultOut : BuilderResultPort;       // IF-107: the record of a builder run
        port buildPort : ~BuildPort;              // IF-106: the command is a client of the build route
        part workflow {
            doc /* N-6.1: the stored workflow `context.build` and its node types: read, flag, chunk, a map with the two model steps and the
                   checks, merge duplicates, collect (REQ-CGB-001 to 032; option 1 of spike C ported unchanged, D-525). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part readStage {
            doc /* N-6.1: the library node `code.read_context`: the confirmed items of the graph named in a step's `descriptor.context`,
                   best word overlap first, within the budget, never an item marked proposed (REQ-CGB-033 to 038). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part command {
            doc /* N-6.2: `tools/build_context.py <files or folder>` (REQ-CGB-039 to 043). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
    }

    part def MiaSystem {
        doc /* The whole of MIA on one host: browser-side parts (served by MIA) and host-side parts.
               One owner, one running exchange at a time, one memory. */

        port chat : ChatPort;
        port expression : ExpressionPort;
        port audio : AudioPort;
        port llm : LlmPort;
        port search : SearchPort;
        port scholar : ScholarPort;

        part frontEnd : WebFrontEnd;
        part webApp : WebApplication;
        part graphApp : GraphApp;
        part conversation : ConversationCore;
        part taskRuntime : TaskRuntime;
        part verifier : VerificationSuite;
        part research : ResearchSuite;
        part voice : VoiceSubsystem;
        part observability : Observability;
        part evaluation : Evaluation;
        part learning : LearningLayer;
        part persistence : Persistence;
        part operation : OperationLayer;
        part contextGraphBuilder : ContextGraphBuilder;
        part kokoro : KokoroCore;               // G-V4.KOKORO (planned): the core as its own part; today's parts above still hold its code

        // boundary ports are delegated to the parts that own the conversation
        bind chat = webApp.chat;
        bind expression = webApp.expression;
        bind audio = voice.audio;
        bind llm = taskRuntime.llm;
        bind search = research.search;
        bind scholar = research.scholar;

        // main internal flows
        interface expressionLink : ExpressionLink connect webApp.expression to frontEnd.expression;
        interface eventsFromRuntime : EventLink connect taskRuntime.events to observability.sink;
        interface eventsFromResearch : EventLink connect research.events to observability.sink;
        interface graphApiLink : GraphApiLink connect webApp.graphPort to graphApp.graphPort;   // IF-104 v2 (G-V4.VIEW)
        interface buildLinkCommand : BuildRouteLink connect webApp.buildPort to contextGraphBuilder.buildPort;   // IF-106 (G-V4.BUILDER)
        interface buildLinkEditor : BuildRouteLink connect webApp.buildPort to graphApp.buildPort;               // IF-106 (G-V4.BUILDER)
        interface builderResultLink : BuilderResultLink connect contextGraphBuilder.resultOut to webApp.builderResultIn;   // IF-107 (G-V4.BUILDER)
        interface eventsFromVerification : EventLink connect verifier.events to observability.sink;
        interface coreSetupLink : CoreSetupLink connect kokoro.setup to webApp.coreSetup;                  // IF-406 (G-V4.KOKORO)
        interface accessCheckLink : AccessCheckLink connect webApp.accessCheck to kokoro.accessCheck;      // IF-410 v2 (G-V4.KOKORO)
        interface registrationLink : AgentRegistrationLink connect kokoro.registration to webApp.registration;   // IF-407 (A-376)
        interface contextGraphsLink : ContextGraphsLink connect kokoro.context to webApp.contextGraphs;            // IF-408 (A-376)
        interface modelAccessLink : ModelAccessLink connect kokoro.modelAccess to webApp.modelAccess;              // IF-409 (A-376)
        interface chatModelLink : ModelAccessLink connect kokoro.modelAccess to conversation.modelAccess;          // IF-409 (A-376)
    }

    /* The single instance used by the allocation and by the context. */
    part mia : MiaSystem;

    // ---------------------------------------------------------------- browser-side

    part def WebFrontEnd {
        doc /* Served by MIA, runs on the viewer's device. The chat is plain HTML, CSS and ES modules;
               the character is a Godot web export in an iframe, reached through a postMessage bridge. */
        port expression : ~ExpressionPort;
        port chat : ~ChatPort;

        part chatPage {
            doc /* Bubbles, markdown, streaming, composer, command palette, mood line, themes. */
            @Implementation {
                :>> status = ImplementationStatus::built;
                :>> modules = ("templates/index.html", "templates/static/chat/app.js",
                               "templates/static/chat/chat.js", "templates/static/chat/chat-model.js", "templates/static/chat/mood.js",
                               "templates/static/chat/login.js", "templates/static/chat/account.js", "templates/static/chat/api.js",
                               "templates/static/chat/socket.js", "templates/static/chat/workspace.js", "templates/static/chat/panels-model.js",
                               "templates/static/chat/skill-run.js", "templates/static/chat/skill-run-model.js", "templates/static/chat/skill-run-shares.js",
                               "templates/static/chat/composer.js", "templates/static/chat/palette.js", "templates/static/chat/markdown.js",
                               "templates/static/chat/menu.js", "templates/static/chat/layout.js", "templates/static/chat/caption.js",
                               "templates/static/chat/view-menu.js", "templates/static/chat/settings.js", "templates/static/chat/theme.js",
                               "templates/static/chat/a11y.js", "templates/static/chat/storage.js", "templates/static/chat/i18n.js",
                               "templates/static/chat/i18n", "templates/static/chat/tokens.css", "templates/static/chat/layout.css",
                               "templates/static/chat/messages.css", "templates/static/chat/components.css");
            }
        }
        part characterRenderer {
            doc /* Godot 4 web export, toon shading, expression engine, gestures, blinking, idle motion. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("ui/godot", "ui/tools/export_character.py"); }
        }
        part expressionEditor {
            doc /* Slider panel and gesture editor; writes presets through the preset API with the editor token. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("ui/godot"); }
        }
        part hostBridge {
            doc /* Messages between the chat page and the character (expression, background, view, viewport_inset). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("templates/static/chat/character.js", "ui/godot"); }
        }
        part audioPlayer {
            doc /* Exactly one page plays the speech audio; reports speaking state back. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("templates/static/chat/sound.js"); }
        }
        part skillsPanel {
            doc /* Target (FB-01): beside the chat on the same page, a tab on the phone; not a tab of the modal workspace dialog.
                   A status card per skill run (phase, budgets, counts, pause, resume, stop), the full result and the links to its
                   files and report; lists the runs of the shared chat history after a reload. Replaces the card in the chat list. */
            @Implementation { :>> status = ImplementationStatus::proposed; }
            @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
        }
        part skillsWindow {
            doc /* Target (iteration 2, FR-43): a window of its own, apart from the skills panel of FB-01 that shows runs: lists skills,
                   shows and edits workflow graphs and context graphs, versions and diff. Only the owner writes; promotion draft,
                   tested, trusted. Redesign of the graph app (N-5) takes it up; the graph drawing library is not chosen (FB-02). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
            @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
        }
    }

    // ---------------------------------------------------------------- host-side

    part def WebApplication {
        doc /* Flask and Socket.IO server: page, chat events, REST for history, presets and gestures.
               G-V4.GRAPHSTORE.TRANSFER, built (T-06, A-195; REQ-API-060 to 066): the copy setting (`copy`, `autosync`) on top of the store
               setting; graphs read from the copy and written to the live store; a copy of a newer format read from the live store instead;
               AutoSync (graph_store_transfer.AutoSync) at start and at an orderly stop, a live store that does not answer logged, not fatal;
               the real live and copy fields of GET /api/v2/store with the lag from lag_summary; the live store opened lazily and kept
               (web_app._LiveStore, V-3 of VIEW). */
        port chat : ChatPort;
        port expression : ExpressionPort;
        port graphPort : GraphApiPort;
        port buildPort : BuildPort;                // IF-106 (A-291)
        port builderResultIn : ~BuilderResultPort; // IF-107 (A-291)
        port accessCheck : AccessCheckPort;        // IF-410 v2 (G-V4.KOKORO, planned): MIA's owner check, handed to the core's graph web part
        port coreSetup : ~CoreSetupPort;           // IF-406 (G-V4.KOKORO, planned): web_app.py builds the core's services through the set-up (T-05)
        port registration : ~AgentRegistrationPort; // IF-407 (A-376): MIA's tables, functions, scorers and texts
        port contextGraphs : ~ContextGraphsPort;    // IF-408 (A-376)
        port modelAccess : ~ModelAccessPort;        // IF-409 (A-376)

        part chatService {
            doc /* chat_send, stop, queue of one, background exchange, deltas, rate limit. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("chat_service.py", "chat_api.py", "web_app.py"); }
        }
        part chatLog {
            doc /* Append-only JSON lines, bounded, independent of the LLM memory. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("chat_log.py"); }
        }
        part moodTracker {
            doc /* Mood and activity of the status line, phrases from moods.json, hold time. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("moods.py", "moods.json"); }
        }
        part skillTurnRelay {
            doc /* Target (FB-01): hands a running skill's questions, the phases it declares worth telling and, at the end, its full
                   result to the chat path, so that the chat model words status messages and the summary in persona like any chat
                   turn; adds the link to the full result by code; keeps the questions, the answers, the summary and the last
                   status message of a run in the model history. Today chat_service.py posts questions and the full result itself. */
            @Implementation { :>> status = ImplementationStatus::proposed; }
            @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
        }
        part presetsApi {
            doc /* Presets, gestures, backgrounds; token-protected writes; expression generation from a description. */
            @Implementation {
                :>> status = ImplementationStatus::built;
                :>> modules = ("presets_api.py", "preset_store.py", "gesture_store.py", "expression_llm.py");
            }
        }
        part accessControl {
            doc /* Sessions guard every route while accounts are on (FR-21); editor and chat tokens while they are off; allowed origins, content security
                   policy; the internal token of the helper processes (D-149: with accounts off every route is open, an accepted deviation). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("web_app.py", "presets_api.py", "api_sessions.py", "internal_auth.py"); }
        }
        part accountService {
            doc /* Accounts created by the owner, passwords as salted slow hashes, sessions, login throttling, password change (N-2.1). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("accounts.py", "accounts_api.py", "api_sessions.py"); }
        }
        part graphApi {
            doc /* The workflow and graph API for the graph app (IF-104 over HTTP) on the workflow library (IF-203), behind the session guard (N-2.1 T-04). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:web/graph_api.py"); }
        }
        part graphApiV2 {
            doc /* Target (G-V4.VIEW, REQ-API-018 to 051): IF-104 v2 under /api/v2 beside v1, a Flask blueprint in graph_api_v2.py (all eleven routes since T-06;
                   entry create_app(backend, accounts_store, store, allowed_origins), REQ-API-030), adapted from the prototype's graph_proto_app.py (R5)
                   on CORE's GraphModel. Reads (list, graph, versions, arrangement, changes, store, me) for every session; check, save, restore and
                   arrangement writes for the owner only; the store (files or PostgreSQL) named by the store setting; a refused save names the
                   broken rule (IF-301 v4 of RULES); the record of changes derived, checked and written once.
                   G-V4.CONTEXT (built in T-04): the context entry of the `kinds` answer of IF-104 v3 (graph_profiles.py, REQ-API-067; it
                   supersedes REQ-API-072) and the header fields `categories`, `relations`, `budget` in the graph body of check and save (A-226,
                   REQ-API-068); route 8 `check` answers, when no rule breaks, the record check's refusal as `refused` {"rule", "detail"}
                   from GraphModel.record_refusal, so the page withholds Keep before Keep refuses (TD-120's target, D-656, IF-104 v3 golden
                   17, A-230); the route itself, `change_header` and restore with the rule report are G-V4.EDIT's (A-210, D-646 (1)).
                   G-V4.EDIT (target, IF-104 v3, A-210): route 12 `kinds` from a profile table beside the registry of kinds (the workflow
                   entry with its field lists until IF-301 v6, D-614 (2); a kind without a profile and, until CONTEXT, `context` not
                   editable), route 13 `toolbox`, one guard `unknown_kind` / `not_editable` on save and restore before any other check of
                   the body, header fields refused for a workflow graph, `change_header` entries derived and required in the editor's list
                   (REQ-API-069 to 078). Routes 12 and 13 built in T-01 (profile table in graph_profiles.py); guard (reading
                   graph_profiles.kinds_answer(), ASM-12), header fields and `change_header` built in T-02. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:web/graph_api_v2.py", "MIA-Kokoro:graph_profiles.py"); }
        }
        part copyStepRoute {
            doc /* Target (G-V4.EDITPLUS, HR-003 to HR-005, FR-94): route 14 `copy-step` of IF-104 v3 (A-210) beside the other routes of
                   graph_api_v2.py: after session, `Origin` and owner the kinds of both graphs first (`kinds_differ` with both kinds, then
                   `unknown_kind`, `not_editable`), then the body (`invalid`, `same_graph`, `not_found` step, `name_taken`); the step of the
                   source's version (`version`, default the current one) copied deep and without connections under `name` (default the
                   step's ID) into a new version of the target authored by the account, with one record of kind `editor` holding one
                   `add_step` entry; the target with the step checked by the rules of its kind and route 8's record check as route 9 does
                   (`rules_broken`, `refused`; the record check is G-V4.CONTEXT's, D-656); the source graph gets no version; every
                   refusal writes nothing (REQ-API-096 to 100). Golden 11 and 12 copy `step.write` of `cp2.multi` after the joint
                   amendment of D-673 (REQ-API-101, D-800). Adapted from the prototype's copy-step route (reuse map R5). Built in
                   T-01: GraphWriter.copy_step and the route `copy_step` of graph_api_v2.py, kept through route 9's `_keep`. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:web/graph_api_v2.py"); }
        }
        part liveStoreWrites {
            doc /* Target (G-V4.EDITPLUS, HR-007 to HR-009, FR-95): the write path of the write routes 9 `save`, 10 `restore`, 11
                   `save_arrangement` and 14 `copy_step` while a copy is set (REQ-API-060): every write goes to the live store and none to
                   the copy directly (REQ-API-066 as changed); after a successful write the written graph is moved into the copy with
                   N-3.1's `move_graph` under the copy's lock before the answer (D-787), and the answer carries the key `copy`: `"moved"`,
                   or `"behind"` when the move did not run (the lock held by a sync, a conflict), the write standing in the live store
                   and the next sync carrying it, one log line naming the graph and why; no key without a copy (REQ-API-102, 103; the key
                   by joint amendment of IF-104 v3, D-794); while the live store does not answer every write route answers 503
                   `store_unreachable` and neither store is written, reads go on from the copy (REQ-API-104). N-3.1's move and sync are
                   used unchanged (TRANSFER). Behaviour: MIA_Behavior::LiveStoreWrite. Built in T-02: `kept` and `_moved` of
                   graph_api_v2.py (move_graph looked up in graph_store_transfer when called), a files live store whose folder is
                   missing answered as not reachable in `_opened`; web_app.py hands MIA's log to the blueprint. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:web/graph_api_v2.py", "web_app.py"); }
        }
        part variantStore {
            doc /* Target: character variants as data (shown or hidden parts, colours), stored like presets; a workflow names one, the chat has the default. */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("preset_store.py", "presets_api.py"); }
        }
    }

    part def GraphApp {
        doc /* Target: web page of the same stack that shows workflow graphs as nodes and edges, as the ArangoDB web interface does,
               and edits each node and edge as a JSON dictionary on the shared database. Text data only.
               G-V4.VIEW: the whole frame of the owner's layout (D-425) in the main app's look (D-431), read-only, through IF-104 v2 only (HR-002). */
        port graphPort : ~GraphApiPort;
        port buildPort : ~BuildPort;               // IF-106: 'Build from file' in the editor (A-291, D-534)
        part pageFrame {
            doc /* Target (G-V4.VIEW): top band, left column, picture, actions, history and replay row, graph status; the areas of EDIT, REPLAY
                   and RUN present and empty, each with one quiet line; the main app's tokens.css copied unchanged and kept identical by a check,
                   own styles only from its tokens; light and dark; keyboard reach; no outside request; the page sends only GET (REQ-GA-012 to 016, 022, 041 to 043).
                   G-V4.EDITPLUS (target, TD-91, HR-010): a route that fails other than by "not logged in" or "store does not answer", or does
                   not answer at all, is named with its reason in one status-band line and the picture and places stay (REQ-GA-045 as changed). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/index.html", "graph_app/app.js", "graph_app/viewer.js", "graph_app/api.js", "graph_app/graph.css", "graph_app/tokens.css"); }
        }
        part graphList {
            doc /* Target (G-V4.VIEW): the list of stored graphs with kind, the filter by name or description, the store shown read-only, opening a graph in its current version (REQ-GA-017 to 021, 023).
                   G-V4.EDITPLUS (target, TD-94, HR-011): only the graph chosen last is drawn, an answer for an earlier choice dropped (REQ-GA-021 as changed). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/viewer.js", "graph_app/list-filter.js", "graph_app/store-note.js"); }
        }
        part graphView {
            doc /* Node-and-edge view with a vendored graph library (plain HTML and JavaScript, no build step).
                   G-V4.VIEW: every step and connection, what cannot be drawn, kinds and attention marks, text as text, the saved arrangement or
                   physics with a fixed seed and solver, moved steps stay, the layered reset, the settings in one place (REQ-GA-024 to 035).
                   G-V4.EDITPLUS (target, TD-92, HR-012): an untrusted step drawn with a solid `--danger` border of 2 px, a missing step with a
                   dashed `--text-muted` border, also in the hexagon renderer (drawing.js, step-marks.js; REQ-GA-158, REQ-GA-027 as changed).
                   G-V4.CTXQUALITY S1b: a step of a context graph is labelled with its name, else its title, else its ID, a connection with
                   its relation, both cut after the limit route 1 answers (adapter.js; REQ-GA-215, 217, A-348); a plain drag moves in every
                   mode, a Shift-drag between two steps connects in edit mode (drawing.js; REQ-GA-219, 220). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/drawing.js", "graph_app/adapter.js", "graph_app/step-marks.js", "graph_app/problems.js", "graph_app/arrangement.js", "graph_app/settings.js", "graph_app/vendor"); }
        }
        part detailsColumn {
            doc /* Target (G-V4.VIEW): the left column: content of the selected step or connection as read-only fields and stored text, trust and lifecycle in words, empty when nothing is selected (REQ-GA-036, 037, 044).
                   G-V4.EDITPLUS (target, TD-93, HR-013): the five trust fields of every processing or loop-controlling step, also without
                   trust data of its own, a missing field shown as "none" (panel.js; REQ-GA-037 as changed).
                   G-V4.CTXQUALITY S1b: the ID of a step, the state of an item as a line of its own, a connection's relation in full
                   (REQ-GA-216, 217, 218). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/viewer.js", "graph_app/panel.js"); }
        }
        part historyList {
            doc /* Target (G-V4.VIEW): the versions of the open graph newest first, an earlier version shown read-only with its number and time, previous and next (REQ-GA-038 to 040). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/viewer.js", "graph_app/history.js"); }
        }
        part contextEditing {
            doc /* G-V4.CONTEXT, on G-V4.EDIT's editor core, D-631: the context profile in the editor (step types from the
                   header, a source note on every item, only the relations the two ends allow), the header edited as JSON text and copied
                   from another context graph in the working copy, shape, colour and name per category from a page-side table with its
                   legend, every piece of context content put in as text (REQ-GA-046 to 055). Content: ContextGraphContent.
                   Built so far (T-05): in edit-model.js the profile for the working copy (profileFor: types from the header's categories
                   with their fields, then the source note; text fields multi-line, D-659), relationsBetween and connectionFields (the
                   relation choice of the two ends), the header fields in the working copy, setHeader and copyDefinitions with their
                   change_header entries; in edit-panel.js the header part (JSON text, copy from another graph of the kind) and the
                   textarea of a multi-line field; in editor.js their wiring (type choice and relation choice recomputed, the connect
                   note, the header text following undo, copyDefinitions of the controller) and route 8's `refused` in the rule report
                   with Keep withheld (D-656, TD-120); copyDefinitions brings the categories a copied relation needs along (D-856).
                   T-06: the page-side look table (context-look.js LOOK, a default), the look of a context step (step-marks.js lookOf, read
                   for the kind context only) in the picture (adapter.js: shape, colour, label "<ID>\n<category name>") and its colour
                   in the drawing (drawing.js, the border); the legend (legend.js: the categories of a context graph, the step types of a
                   workflow graph after D-658, none for another kind) over the picture (viewer.js, graph.css); names put in as text only.
                   T-07: copyDefinitions brings no category whose name the header has under another ID, the copy message names the
                   clash (D-858). Built (D-859 (2), set at CONTEXT's Commit after Verify); graph.css holds the legend's rules. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/edit-model.js", "graph_app/edit-panel.js", "graph_app/editor.js", "graph_app/context-look.js", "graph_app/legend.js", "graph_app/adapter.js", "graph_app/step-marks.js", "graph_app/drawing.js", "graph_app/viewer.js", "graph_app/graph.css"); }
        }
        part editorCore {
            doc /* Target (G-V4.EDIT): the editor core in layout B (D-616): a working copy with undo and redo, nothing written before Keep;
                   add, remove and connect (also by dragging from step to step, D-617); the rule report of route 8 after every change, Keep
                   disabled while a rule is broken; Keep with expected_version and the entries with their reasons, a conflict told with the
                   working copy intact; Discard and leaving ask first (D-620, D-621); Restore beside each older version (D-619); forms,
                   choices and checks only from the kinds answer (HR-001); a kind the editor cannot change shown read-only with its reason;
                   a placed step can be dragged again (D-618); light and dark, keyboard, Tab order (REQ-GA-056 to 089, REQ-GA-043 changed).
                   Drawing, selection and opening stay in viewer.js, which offers the editor an interface (finding 19, D-616 F19): the
                   selection while editing, the opened graph or version, a working copy drawn in place of the stored steps, the places for
                   the arrangement, the graph opened again after Keep. Content: WorkflowEdit.
                   Built so far (T-03): the viewer's editor interface in viewer.js; in drawing.js a placed step can be moved again
                   (REQ-GA-064, D-670) and the connecting drag (setConnecting, onConnect). T-04: the editor core in editor.js (edit mode,
                   working copy, entries with reasons, the check after each change, Keep, conflict and refusals, Discard and leaving with the
                   in-page confirmation, beforeunload), the pure working-copy functions in edit-model.js, undo and redo in undo-stack.js, the
                   routes kinds, check, save and restore in api.js. T-05: Restore beside each older history entry and for an older version
                   shown, the kind note of a kind the editor cannot change (editor.js); the forms of steps and connections with the
                   other-fields text, the checks of a typed value and of need_one_of, and the choice from a list answer (toolbox, route 13) in
                   edit-panel.js and edit-model.js. T-06: layout B (the side panel in a third grid column while editing, the rule report
                   and Keep with Discard sticky, graph.css with tokens only), the actions row moved before the left column for the Tab order
                   (D-672), Edit a tab stop during a session (aria-disabled), the editor's controls only when route 1 says owner, a
                   connection's ends named in the changes as text. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("graph_app/editor.js", "graph_app/graph.css", "graph_app/edit-model.js", "graph_app/edit-panel.js", "graph_app/undo-stack.js", "graph_app/viewer.js", "graph_app/api.js", "graph_app/drawing.js", "graph_app/app.js"); }
        }
        part arrangementSave {
            doc /* Target (G-V4.EDITPLUS, HR-001, HR-002, FR-74): the owner's "Save arrangement" button in the actions row on the current
                   version, also for a kind the editor cannot change and during an editing session (D-788, D-611 (3)); one route 11
                   request with the places of all drawn steps, said in the band with the number of places kept; one route 11 request
                   right after a successful Keep with the places of all drawn steps of the kept version (D-789); no button on an earlier
                   version, during a playback or comparison of REPLAY's replay part (D-696) or while the live store does not answer; a
                   drop alone saves nothing (REQ-GA-032, D-788) (REQ-GA-140 to 145, REQ-GA-043 as changed). Uses the places offered by
                   viewer.js (EDIT's editor interface); adapted test-first from round 02's arrangement.js (reuse map R6, keep+tests).
                   Behaviour: MIA_Behavior::KeepThenArrangement, SaveArrangementPress. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/editor.js", "graph_app/api.js", "graph_app/viewer.js"); }
        }
        part copyForm {
            doc /* Target (G-V4.EDITPLUS, HR-004, HR-006, HR-014, FR-94): the copy form in the left column for a selected step of the
                   shown stored version, to the owner only and outside an editing session (D-790); targets only the other graphs of the
                   source's kind whose kind route 12 answers editable (from route 3 and route 12, ASM-EDITPLUS-3); the step's ID as the
                   proposed name; one route 14 request on confirm, the button inactive until a target is chosen; a copy made named in
                   one band line, the source graph staying shown (D-799); a refusal named in words in the form, its choices kept;
                   everything put in as text (REQ-GA-146 to 152). Adapted from round 03's copy-panel.js (reuse map R8).
                   Behaviour: MIA_Behavior::CopyFromForm. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/editor.js", "graph_app/api.js"); }
        }
        part newGraphForm {
            doc /* G-V4.CTXQUALITY, slice S1b (FB-024): the "New graph" button beside the graph list and its form, to the owner only: an ID,
                   a kind of those route 12 answers editable, an optional description; one route 15 request; then the list read again and
                   the new graph opened; a refusal said in the form, what was typed kept; not offered while the live store does not
                   answer (REQ-GA-212, 213, 214, 223). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/new-graph.js", "graph_app/editor.js", "graph_app/api.js", "graph_app/viewer.js", "graph_app/graph.css"); }
        }
        part readOnlyNotice {
            doc /* Target (G-V4.EDITPLUS, HR-008, HR-009, FR-95): while route 2 answers `live_reachable: false`, or after a write answered
                   503 `store_unreachable`, no Edit, Restore, "Save arrangement" or copy form, the edit state `read-only`, and one band
                   line with the reason and a "Try again" button (D-795); a refused write keeps the working copy and the drawn places
                   (D-791); "Try again" asks route 2 once, nothing runs in the background; a store that still does not answer is added
                   to the notice with the time of the try; an answer `copy: "behind"` said in one band line (D-794) (REQ-GA-153 to 157,
                   159, REQ-GA-017 as changed). Read-only from `store.live_reachable` and `me.owner` only, no new field (D-471 (3)).
                   Behaviour: MIA_Behavior::EditorWriteStates. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/store-note.js", "graph_app/viewer.js", "graph_app/editor.js"); }
        }
        part nodeEditor {
            doc /* Edits one node or edge as a JSON document; saving creates a new version. Superseded for the graph app by editorCore (G-V4.EDIT, REQ-GA-002 refined by FR-68, FR-92). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part versionStore {
            doc /* Immutable versions with author and time; history and diff; an edit by a model is a proposal. */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("MIA-Kokoro:library.py"); }
        }
        part graphValidator {
            doc /* The rules of the process graph model (identity, data nodes only connected through processes, cycles only inside a session) and the pipeline validation. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("MIA-Kokoro:pipeline_model.py", "MIA-Kokoro:context_graph.py"); }
        }
        part changeList {
            doc /* Target (G-V4.REPLAY, HR-006, HR-007): the record of the shown version in the replay part of the history row: one line with
                   the version's account, time and start version, the kind of record in words when it is not `editor`; every entry in the order
                   of its n with its operation in words, its target, the fields that differ as "field: before -> after", and its reason or
                   "no reason given"; everything as text, never markup (REQ-GA-091 to 096). A pure module (record in, lines out) plus its
                   place in viewer.js; rewritten test-first from round 02's change-log.js (reuse map R6, D-691). Reads routes 5 and 7 only.
                   Built so far (T-01): the words of a record in change-list.js; the replay part with the list in replay.js, placed in the
                   history row through the viewer's areas() and onHistory (viewer.js); route 7 in api.js; created in app.js. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/change-list.js", "graph_app/replay.js", "graph_app/viewer.js", "graph_app/api.js", "graph_app/app.js"); }
        }
        part playback {
            doc /* Target (G-V4.REPLAY, HR-001 to HR-003, HR-009): the states of a span From -> To computed in the page from routes 4, 5 and 7
                   (D-691): the records of every version after From up to To chained in version order (D-692), an entry applied only where it
                   fits as apply_change of graph_api_v2.py decides (change_header as A-213), a record of kind restore or before_the_record a named
                   jump to the kept content; at each version boundary the played graph compared with the kept version (content as the backend
                   compares) and said identical or not; an entry that does not fit or a boundary that differs is named and the span goes on
                   from the kept version as a named jump (D-697); a failing route said, no step offered. Forward and Back one step (an entry
                   or a jump), no step beyond the ends, the changed step or connection marked added, removed or changed (a removed one drawn
                   until the next step, D-702), a header change named in the playback line; leaving restores the version shown before
                   (REQ-GA-097 to 112). The controls Start, Back, Forward, End, Compare and the choice of From and To sit with the list in the
                   replay part beside the unchanged [data-later=REPLAY] line, the current step highlighted, the left column keeps the
                   selection, places kept from the saved arrangement or the start version's layout, an added step placed without moving the
                   others, keyboard reach (REQ-GA-118 to 124, D-695, D-696, D-698). Only reads (routes 4 to 7), no playback or comparison
                   while an editing session runs (REQ-GA-125 to 127, D-705). The playback rule exists twice (Python and JavaScript); the
                   contract check ReplayAgreesWithBackendCheck holds this module to apply_change (REQ-GA-128, 130, 131). Rewritten
                   test-first from round 02's replay.js (reuse map R4, R6). Built so far (T-02): applyEntry and playSpan in playback.js
                   (entries only; a span ends at an entry that does not fit until T-03's jumps); Start, Forward, Back and End with the played
                   graph and its marks in replay.js; the viewer's drawPlayed (viewer.js); the `change` mark and its word in drawing.js. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/playback.js", "graph_app/replay.js", "graph_app/viewer.js", "graph_app/drawing.js"); }
        }
        part comparison {
            doc /* Target (G-V4.REPLAY, HR-004): the net difference of two kept versions (From and To of the playback's choice, D-701),
                   computed in the page from route 4 as derive of graph_api_v2.py gives it and in its order: steps, connections, the
                   description and header fields added, removed or changed, each line with old and new content; both versions drawn in one
                   picture with the places of the earlier one, each added, removed and changed step or connection marked with its own colour
                   from the tokens and its word; two identical versions said not to differ (REQ-GA-113 to 117). Works for versions kept before
                   the record (NFR-20). The contract check ReplayAgreesWithBackendCheck holds it to derive (REQ-GA-129). Rewritten test-first
                   from round 02's compare.js (reuse map R4). Built so far (T-04): difference in comparison.js; Compare, the
                   [data-difference] list, the "do not differ" line and the picture of both versions in replay.js, drawn through the viewer's
                   drawPlayed as a playback is (places as there, D-696); the three mark colours in drawing.js from the main app's tokens
                   --ok, --danger and --warn (tokens.css stays the byte-identical copy, REQ-GA-014). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("graph_app/comparison.js", "graph_app/replay.js", "graph_app/viewer.js", "graph_app/drawing.js"); }
        }
    }

    part def ConversationCore {
        doc /* The persona's side: conversation history, calibration, emotions, penalties, dreaming. */
        port events : ~EventSink;
        port modelAccess : ~ModelAccessPort;        // IF-409 (A-376): the chat calls the model through the core

        part communicator {
            doc /* History, calibration message, streaming through the model, emotion keyword, penalties, dreaming (summaries). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("communicator.py"); }
        }
        part expressor {
            doc /* Maps emotion keyword to preset, gesture and voice clip; emits the expression event. */
            @Implementation {
                :>> status = ImplementationStatus::built;
                :>> modules = ("expressor.py", "emotion_map.json", "expressions.json");
            }
        }
        part behaviourRules {
            doc /* Speech rules as detectors with silent repair; target: all behaviour rules as library entries. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("behaviour.py", "tools/behaviour.py"); }
        }
        part memory {
            doc /* memories.json and long_time_history.json (runtime data, not in git). Target: five tiers with
                   consolidation (FR-14). */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("communicator.py"); }
        }
        part scheduleReminders {
            doc /* Hourly time check; target: a commitment ledger read by code. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("communicator.py"); }
        }
        part persona {
            doc /* The persona file (calibration.txt, not in git): names, pronouns, back story; sent at every start. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("communicator.py"); }
        }
        part feedbackLedger {
            doc /* Target: votes (plus and minus) per category with user, time and subject; scores per category and overall; the story texts. */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part behaviourRegistry {
            doc /* Target: an identity for every votable behaviour, counters of net votes, the chance per opportunity, reset. */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("behaviour.py"); }
        }
        part taskMemoStore {
            doc /* Target: tasks and memos as records, read back word for word by code. Today: the TASK convention in the memory. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("communicator.py"); }
        }
    }

    part def TaskRuntime {
        doc /* Skills, pipelines as data, the library, strategies; the place where a task is run under budgets. */
        port llm : LlmPort;
        port events : ~EventSink;

        // G-V4.CTXQUALITY S1a (A-342, D-1017): the review's keyword step and the shared review steps, the agent view's parts (HR-031)
        private import MIA_AgentView::ReviewKeywordStep;
        private import MIA_AgentView::SearchStep;
        private import MIA_AgentView::SnowballStep;
        private import MIA_AgentView::OrderStep;
        private import MIA_AgentView::ReadStep;
        private import MIA_AgentView::OpenAlexAccess;
        part keywordStep : ReviewKeywordStep { @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("skills/review_keywords.md", "library/nodes/view.review_keywords"); } }
        part searchStep : SearchStep { @Implementation { :>> status = ImplementationStatus::proposed; } }
        part snowballStep : SnowballStep { @Implementation { :>> status = ImplementationStatus::proposed; } }
        part orderStep : OrderStep { @Implementation { :>> status = ImplementationStatus::proposed; } }
        part readStep : ReadStep { @Implementation { :>> status = ImplementationStatus::proposed; } }
        part openAlexAccess : OpenAlexAccess { @Implementation { :>> status = ImplementationStatus::proposed; } }

        part skillStore {
            doc /* skills/*.md with front matter, schemas, prompts, status block lines. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:skill_store.py", "skills/chat.md", "skills/research.md"); }
        }
        part skillRunStore {
            doc /* One stored record per skill run in the table skill_runs (skill, version, account, state, phases, figures, answers, result,
                   material, files, elements), kept by the run recorder and fed by the run observer from the events a skill sends today; the
                   Skill run view and the chat read it through IF-101 v16 and it goes with the chat history (REQ-WFM-130 to 138). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("skill_runs.py", "skill_run_observer.py"); }
            @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
        }
        part pipelineRunner {
            doc /* Executes pipeline graphs of seven node kinds, enforces budgets, emits events, retries locally;
                   core.py loads a skill, takes its pipeline from the library and runs it;
                   run_workflow.py runs a workflow of the library (IF-202) and gives the harness its access (IF-105),
                   tools/sync_workflows.py writes one library workflow per skill (D-112).
                   G-V4.GRAPHAPI.RUN (planned): graph_run.py reads the loaded graph of IF-301 v5 and runs one step at a time; a skill whose
                   graph is stored runs from its newest version, and the run record names graph and version (REQ-RUN-040 to 045).
                   G-V4.GRAPHSTORE.MIGRATION (planned): the app gives Core the live graph backend as its store (REQ-RUN-065); a run that uses no
                   stored graph writes `graph_unused` with its reason (none_stored, variant, ask_user, not_convertible, store_error; REQ-RUN-061 to
                   063, TD-96, TD-99); a stored graph without the skill's answer step is refused before any call (REQ-RUN-064, TD-97);
                   sync_skills and tools/sync_workflows.py write no derived document any more (REQ-WFM-227). */
            @Implementation {
                :>> status = ImplementationStatus::built;
                :>> modules = ("MIA-Kokoro:core.py", "MIA-Kokoro:pipeline.py", "MIA-Kokoro:pipeline_model.py", "MIA-Kokoro:schema_check.py", "run_workflow.py", "tools/sync_workflows.py", "MIA-Kokoro:graph_run.py");
            }
        }
        part libraryStore {
            doc /* Versioned node and pipeline entries, statuses, SQLite index, selection, statistics.
                   G-V4.REVIEWCTX (planned, data only): new versions of the review nodes and pipelines and of research.escalate read the review's graph and the
                   field graph that the registry ctx.fields names (REQ-RCX-006 to 034). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:library.py", "tools/library.py", "library/nodes", "library/pipelines"); }
        }
        part planner {
            doc /* Plans as data, typed plans, plan checks in code, router in code. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:plans.py"); }
        }
        part workflowGraph {
            doc /* Target: workflows and agent sessions stored as process graphs and generated into runner configuration.
                   G-V4.CONTEXT (built in T-03, T-04, graph_model.py): the save keeps a context graph's `categories`, `relations` and `budget`
                   in its header and the read gives them per version; each context step is checked against its own graph's categories
                   (REQ-WFM-169 to 171); GraphModel.record_refusal gives the first record the Storage layer would refuse, without writing,
                   for route 8's `refused` (TD-120's target, D-656), and None for a kind without member tables (D-862).
                   G-V4.EDIT (built in T-02, graph_model.py): a stored graph of a kind it does not know is read with its stored kind, each
                   member from the known table that holds its record (REQ-WFM-172, round 05 finding 7).
                   G-V4.GRAPHAPI.RUN (planned): the order of steps on the loaded graph of IF-301 v5, ties by the position of the step in the
                   stored graph (REQ-WFM-166, 167). */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("MIA-Kokoro:context_graph.py", "MIA-Kokoro:graph_model.py"); }
        }
        part scheduler {
            doc /* Target: from the graph and the measured node costs (a session node: its limits times the cost of one cycle) computes order, overlap, critical path and the estimate of time, calls and tokens; refuses a run that exceeds its budget (FR-33). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part storytelling {
            doc /* Premise, outline, scene loop with story state. */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part modelManager {
            doc /* Starts or addresses Ollama, pulls missing models, light and full profiles, GPU modes. */
            @Implementation {
                :>> status = ImplementationStatus::built;
                :>> modules = ("install_lama.py", "ollama_remote.py", "cpu_threads.py");
            }
        }
        part toolbox {
            doc /* Target (iteration 2, FR-38): transforms by ID in a form that can be stored and exchanged outside MIA; two independent
                   states: trust (untrusted, trusted: security) and lifecycle (draft, tested, retired: performance, D-187); a node whose
                   transform is not trusted does not run (TB-exchange). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
            @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
        }
        part snapshotStore {
            doc /* Target (iteration 2, FR-47, G-V2): named snapshots of the skill set (skills, workflow graphs, context graphs, transforms with trust status and lifecycle, model pins), list, restore; a restore keeps the former state as a snapshot and deletes no version; owner only.
                   G-V4.GRAPHSTORE.MIGRATION (planned, IF-203 v4, A-240): a snapshot names the newest version of every stored graph (graph items);
                   a restore saves the named content as a new version with a `restore` entry, through the keep path of the graph API v2, and rolls
                   back on a broken rule; an item of an old graph whose row was removed restores the stored version its `migrate` entry names
                   (REQ-WFM-222 to 225). */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("MIA-Kokoro:snapshot_store.py", "MIA-Kokoro:workflow_library.py"); }
            @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
        }
        part debateRunner {
            doc /* Target (iteration 2, FR-39): runs the debate definition of a master node on MIA's own runner: agents (models with
                   skill files, or routines), the relation graph, variants per machine, finalization criterion as a function
                   (check, judge or vote, person, budget end), budgets, calibrated judge. */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("MIA-Kokoro:pipeline.py", "MIA-Kokoro:verification.py"); }
            @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
        }
        part skillConverter {
            doc /* Target (iteration 2, FR-45): moves one skill and its pipeline onto the new graph form; the old runner keeps the
                   skill until the converted version reproduces the old outcomes on the same suite with the same pins. */
            @Implementation { :>> status = ImplementationStatus::proposed; }
            @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
        }
        part graphMigration {
            doc /* G-V4.GRAPHSTORE.MIGRATION (planned, new module graph_migration.py, listed in the modules once it exists): the move of the old document form (tables workflows, context_graphs) into stored graphs,
                   every version oldest first with a `migrate` entry, all or nothing; the trial on a throw-away copy; the report with the
                   fingerprint of the old rows; the owner's removal of the old rows with an archive first (REQ-WFM-200 to 215); the commands
                   move-documents and retire of migrate.py; the review graph seeded in the stored form (REQ-WFM-226). */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("migrate.py", "extensions/review/review_entry.py"); }
        }
        part graphImport {
            doc /* G-V4.GRAPHSTORE.MIGRATION (planned, new module graph_import.py, listed in the modules once it exists): a skill's pipeline, converted and bound as RUN's checks convert it, stored once as the graph
                   `<pipeline name>@<pipeline version>`; a later import lists the differences and adds a version only with the owner's yes; no
                   skill record is written (D-571); the nine user-interface skills are refused until SWITCH (REQ-WFM-216 to 219, 221); the
                   command import of migrate.py; tools/eval.py stores its throw-away graph through the same function. */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("tools/eval.py"); }
        }
        part skillScaffold {
            doc /* Target: template, checklist and time record for the path from idea to promoted skill (FR-20). */
            @Implementation { :>> status = ImplementationStatus::proposed; :>> modules = ("tools/library.py"); }
        }
    }

    part def VerificationSuite {
        doc /* Everything that decides whether a statement may be believed. Code first, models last. */
        port events : ~EventSink;

        part hardChecks {
            doc /* fixed_code, script, citation, web_confirm, injection signals; one result vocabulary. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:checks.py", "library/nodes"); }
        }
        part verificationStyles {
            doc /* single, consistency, cops, trial, jury as pipelines (drafts, not yet measured). */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("MIA-Kokoro:verification.py", "library/pipelines"); }
        }
        part sandbox {
            doc /* bubblewrap and rootless podman tiers; refuses instead of weakening. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:sandbox.py", "MIA-Kokoro:sandbox_runner.py", "tools/sandbox"); }
        }
        part webBroker {
            doc /* The only way a sandboxed script reaches the web, over stdin and stdout. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("broker.py"); }
        }
        part toolDoor {
            doc /* the one door to the tools of a workflow step (IF-402): counts the calls of a run, labels every output with its trust; A-42 */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("tool_calls.py"); }
        }
        part claimExtractor {
            doc /* Claims out of prose with anchored quotes; rule-based and model-based variants. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:extraction.py", "MIA-Kokoro:skills/extract_claims.md"); }
        }
    }

    part def ResearchSuite {
        doc /* Lookup (built) and literature review (in progress), with their tools. */
        port search : SearchPort;
        port scholar : ScholarPort;
        port events : ~EventSink;

        part webTools {
            doc /* Search with SearXNG and DuckDuckGo fallback; page fetcher with safety rules; web log. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:web_tools.py", "searxng_control.py", "tools/searxng"); }
        }
        part lookup {
            doc /* Quick fact check: baseline, decompose, escalate, typed-plan pipelines. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:research.py", "research_chat.py", "MIA-Kokoro:research_score.py"); }
        }
        part scholarClients {
            doc /* OpenAlex, Crossref, PubMed, arXiv, Semantic Scholar; cache; cut-off; retraction status. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("scholar.py", "tools/scholar_check.py"); }
        }
        part sourceTrust {
            doc /* Prior trust per source class and venue, with reasons; owner's edits. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("source_trust.py", "MIA-Kokoro:library/source_trust.json"); }
        }
        part reviewRequest {
            doc /* Question, scope, cut-off, budget in slices with checkpoints. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("extensions/review/review_request.py"); }
        }
        part pdfReader {
            doc /* PDF to text only inside a bubblewrap wall. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("pdf_text.py"); }
        }
        part reviewCases {
            doc /* Reference cases from published reviews, reference-list parsing, scoring; real cases paused at 2c. */
            @Implementation {
                :>> status = ImplementationStatus::partly;
                :>> modules = ("extensions/review/review_case.py", "extensions/review/review_score.py", "tools/build_review_cases.py", "eval/suites/review_toy");
            }
        }
        part reviewPipeline {
            doc /* Planner roles, screening, weighing, synthesis, answerability, report (phases 2d to 6). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part methodTransfer {
            doc /* Optional: problem signature, template catalogue, transfer scout. */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
    }

    part def VoiceSubsystem {
        doc /* Speech on the host: filter, synthesise, apply the voice effect, stream sentence by sentence. */
        port audio : AudioPort;

        part textFilter {
            doc /* Removes actions, markup and stage directions before speaking. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("speech_text.py"); }
        }
        part synthesizer {
            doc /* Kokoro on onnxruntime in its own process. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("speak.py"); }
        }
        part voiceEffect {
            doc /* Pitch, formant and sparkle presets (anime, robot, tiny). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("voice_effects.py"); }
        }
        part streamer {
            doc /* Sentence-wise speech during streaming, numbered lines, clean-up. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("speech_stream.py", "audio_router.py"); }
        }
        part voiceLines {
            doc /* Short lines per mood and event (text plus audio file), intro and attention sounds with a chance; chosen at random among several; missing files skipped. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("expressor.py", "expressions.json", "speak.py"); }
        }
    }

    part def Observability {
        doc /* The log is the source of truth; graphs and explanations are views of it. */
        port sink : EventSink;

        part runLog {
            doc /* Typed events with schema, secret removal, run id. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:events.py", "MIA-Kokoro:run_log.py", "MIA-Kokoro:evidence.py", "run_events.py"); }
        }
        part contentStore {
            doc /* Prompts, answers and pages by hash, retention by age. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("content_store.py"); }
        }
        part contextGraph {
            doc /* Replay of events into a process graph, explain, diff, views within a token budget. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:context_graph.py"); }
        }
        part explainTool {
            doc /* list, show, explain, cost, problems, diff, export, call, reproduce. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("run_explain.py", "tools/run_explain.py"); }
        }
        part reproducer {
            doc /* Repeats a recorded run offline and compares the new graph with the old one. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("reproduce.py"); }
        }
        part webLog {
            doc /* Every query MIA sent to the internet. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:web_tools.py"); }
        }
    }

    part def Evaluation {
        doc /* Harness, suites, metrics and baselines. Offline, on recorded data. */
        part harness {
            doc /* Variants x repeats x suites, cost counting, intervals, paired sign test; workflows through IF-105 (eval_platform.py), the holdout guard
                    around eval_decide.py, the baseline check, and the measurement tools for the first text and the frame rate (N-4.1). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("MIA-Kokoro:harness.py", "MIA-Kokoro:metrics.py", "tools/eval.py", "MIA-Kokoro:eval_platform.py", "tools/decide_guard.py",
                                                                                       "tools/check_baselines.py", "tools/measure_latency.py", "tools/measure_fps.mjs"); }
        }
        part suites {
            doc /* hard_checks, computable, extraction, verdicts, research, research_compound, plans, web_checks, behaviour, review_toy. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("eval/suites", "eval/baselines"); }
        }
        private import MIA_AgentView::ReviewComparison;    // N-4.3's part is the agent view's code part (A-341)
        part reviewComparison : ReviewComparison {
            doc /* N-4.3 (G-V4.CTXQUALITY, A-341, D-1013): the review with and without a context graph on a recorded corpus, the judges
                    CoverageJudge and PairJudge on MP-judge, the decision by the gold findings, the owner's sample and the report
                    (REQ-CTQ-001 to 033; agent view: ReviewComparison, CoverageJudge, PairJudge in MIA_AgentView). */
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part judgeCalibration {
            doc /* LLM judge with a rubric calibrated on the owner's ratings. Built: the calibration record and the flag that leaves an uncalibrated
                    judge's verdicts out (REQ-EVL-003); no judge and no loading of the records yet. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("MIA-Kokoro:harness.py", "tools/label_agreement.py"); }
        }
    }

    part def LearningLayer {
        doc /* Optional ladder: small router, bandit over variants, learned verifier, controller. Level 0 (rules and logging) is the rest of the system. */
        part router {
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part banditOverVariants {
            @Implementation { :>> status = ImplementationStatus::proposed; }
        }
        part approvalGate {
            doc /* Model-made changes are proposals shown as diffs and tried on the test set before the owner decides. */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("MIA-Kokoro:library.py"); }
        }
    }

    part def Persistence {
        doc /* Everything is files on the host (JSON, JSON lines, Markdown, one SQLite index). Target: PostgreSQL in a container behind the storage layer (partly built, N-3.1). */
        part files {
            doc /* data/, memories.json, long_time_history.json, presets, gestures, chat log, runs, store, library. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("config.py", "constants.py"); }
        }
        part storageLayer {
            doc /* The one door to the shared state (IF-102, N-3.1): versions, validation by the table definitions, notices, a file backend and a
                   PostgreSQL backend, accounts, the copy between backends (library export and seed, migration). Partly: the old file stores are
                   not behind it yet (N-2 tasks, D-67, D-105).
                   G-V4.GRAPHSTORE.TRANSFER, in graph_store_transfer.py (REQ-SLY-016 to 039): built (T-01) the whole-store move checked per
                   graph with members before headers; built (T-02) durable file writes and, in both backends, the cut back of a record to a
                   version and, in the file backend, put_file for a plain file below the root (backend operations beside IF-102, for the
                   sync only); built (T-03) the lag and the one-way sync under the copy's lock, the aside file before the cut back, and
                   the lag and sync commands of migrate; built (T-04) the one-graph move and the side records with their graph; built (T-05)
                   the format marker of a set of files and the refusal of a newer or an older set, on the source and the target (check_formats);
                   built (T-06) lag_summary (the lag as the store answer counts it, `since` from the headers) and AutoSync, the sync at the
                   backend's start and orderly stop; a whole-store move into a copy under the copy's lock (D-549); records no graph names
                   listed, set aside and synced like a graph (A-196); PostgresBackend opens a dropped connection again on the next call
                   (V-3 of VIEW, REQ-API-021, 050).
                   G-V4.GRAPHSTORE.MIGRATION (planned): the owner's removal of the old rows uses the backends' existing remove, which removes every
                   version of a record (REQ-SLY-040); the removal itself touches only workflows and context_graphs (REQ-WFM-228, D-569). */
            @Implementation { :>> status = ImplementationStatus::partly;
                              :>> modules = ("MIA-Kokoro:storage.py", "MIA-Kokoro:storage_files.py", "MIA-Kokoro:storage_postgres.py", "storage_copy.py", "migrate.py", "accounts.py",
                                             "graph_store_transfer.py"); }
        }
        part typeRegistry {
            doc /* Target (iteration 2, FR-40, G-V2): the registry of data classes by type ID with the JSON schema of each type; rebuilds a node's class from the stored type ID, refuses an unknown type ID, no pickle. */
            @Implementation { :>> status = ImplementationStatus::proposed; }
            @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
        }
        part graphRecords {
            doc /* Target (iteration 2, FR-40, overlaps TD-21): workflow and context graphs as node and edge records (ID plus JSON
                   with a fixed type) in PostgreSQL through the storage layer; data classes rebuilt from a type ID, types as JSON
                   schemas, versions never deleted. Today a graph is one versioned document (graph_tables.py).
                   G-V4.VIEW: the record tables `arrangements` (one per graph, no version) and `graph_changes` (written once, per kept
                   version) of IF-302 v15 (A-172) in record_tables.py, read and written by the graph API v2 (REQ-RTB-010, 011).
                   G-V4.GRAPHAPI.RULES: the registry of kinds, the rule report and the run check of IF-301 v4 (A-170), in graph_rule_set.py.
                   G-V4.GRAPHAPI.RUN: the loader of IF-301 v5 (A-187), the operation load of graph_rule_set.py (T-01): the one loaded graph
                   (a networkx MultiDiGraph, networkx==3.7) that the order, the graph rules and the run read; (planned, T-02) the rule set's own view and copied cycle finder go.
                   G-V4.CONTEXT (built in T-01, T-02): IF-301 v6 (A-225, A-228): the header of a context graph, the field language (`fields_to_schema`,
                   `category_schemas`), the eight rules of the context kind, `toolbox_id` not empty (REQ-GTB-061 to 072, REQ-GTB-035).
                   Built (T-01) in graph_tables.py: `fields_to_schema`, `category_schemas`, `header_parts` (the parts the rule `header`
                   names, for graph_rule_set.py in T-02), `budget_ok`, the header guard of `check_record`; TYPE_SCHEMAS derived from
                   the field lists TYPE_FIELDS. Built (T-02) in graph_rule_set.py: the context entry of the registry with the eight rules,
                   the rules `header`, `category`, `budget`, `source_note`, `relation` read the header with graph_tables (D-653, A-229).
                   Status partly (G-V4.CONTEXT Verify V-3): the record tables, the rule set, the loader and the context header are built;
                   the rest of the iteration-2 target (data classes rebuilt from a type ID) is not.
                   G-V4.GRAPHSTORE.MIGRATION (planned, IF-302 v16, A-241): a `graph_changes` record of kind `migrate` names the old table, ID,
                   version, author and time each moved version came from (REQ-RTB-040). */
            @Implementation { :>> status = ImplementationStatus::partly; :>> modules = ("MIA-Kokoro:graph_tables.py", "MIA-Kokoro:graph_rules.py", "MIA-Kokoro:graph_rule_set.py", "record_tables.py"); }
            @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
        }
        part database {
            doc /* PostgreSQL in a container with a volume, a health check, migration from files and back, backup and restore (N-3.1). Partly: the
                   database runs in the stack (profile db), but nothing in MIA reads MIA_DATABASE_URL yet (D-139). */
            @Implementation { :>> status = ImplementationStatus::partly;
                              :>> modules = ("deploy/compose.yaml", "deploy/db/001_records.sql", "tools/backup.sh", "tools/restore.sh"); }
        }
    }

    part def OperationLayer {
        doc /* Start, configure, shut down, deploy, expose. */
        part configuration {
            doc /* setup_cfg.json with an example listing every option; report of missing options. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("config.py", "setup_cfg.example.json"); }
        }
        part launcher {
            doc /* python -m MIA: Ollama, speech process, web app, HTTPS proxy; offers the first account once (REQ-OPR-002, D-136). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("__main__.py", "mia_logger.py", "first_account.py"); }
        }
        part shutdownSequence {
            doc /* Orderly stop for Ctrl+C, /break!, /goodnight!, SIGTERM; saves the history. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("shutdown.py"); }
        }
        part httpsAccess {
            doc /* Self-signed proxy on the LAN, Caddy in the compose stack, Tailscale serve for the tailnet. */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("tls_proxy.py", "tailscale_serve.py", "deploy/Caddyfile"); }
        }
        part composeStack {
            doc /* MIA, the graph app (graph), the database (db, profile db), Ollama, SearXNG and Caddy as containers, images pinned by digest; ROCm and NVIDIA
                   overrides; up.sh (start, first account, backup and restore); the runbook (D-127, D-133, D-139, D-145).
                   G-V4.EDITPLUS (target, D-781): the living MVP (compose.live.yaml, deploy-current.sh, D-750 to D-755) runs with no copy
                   set, so every write of its editor stays in its own data volume (REQ-OPR-013).
                   G-V4.VIEW: the release image installs requirements-db.txt, so the database store works in the container (REQ-OPR-011, D-430 (9)). */
            @Implementation {
                :>> status = ImplementationStatus::built;
                :>> modules = ("deploy/compose.yaml", "deploy/Containerfile", "deploy/up.sh", "deploy/RUNBOOK.md", "tools/backup.sh", "tools/restore.sh", "requirements-db.txt");
            }
        }
        part freeCheck {
            doc /* The licence and dependency check: GPL-3-or-later, no paid-API client, no paid host in the web log (REQ-OPR-009, D-145). */
            @Implementation { :>> status = ImplementationStatus::built; :>> modules = ("tools/check_free.py"); }
        }
        part characterTools {
            doc /* Scripts that build the character from its source, export the VRM, pack and unpack the compiled web export. */
            @Implementation {
                :>> status = ImplementationStatus::partly;
                :>> modules = ("ui/tools/setup_character.sh", "ui/tools/export_character.py", "ui/tools/character_pack.py", "ui/character/README.md");
            }
        }
    }
}

package MIA_AgentView {
    private import ScalarValues::*;
    private import MIA_Common::ChangeSource;
    private import MIA_Architecture::*;

    // Annotations of the agent view (agent-app conventions, section 8)
    package Annotations {
        metadata def ModelStep {
            attribute schema : String;
            attribute tools : String;
            attribute tokenBudget : Integer;
            attribute secondBudget : Real;
            attribute pin : String;
            attribute criterion : String;
        }
        metadata def Untrusted { attribute origin : String; }
        metadata def TrustBoundary {
            attribute boundary : String;
            attribute threats : String;
        }
    }
    private import Annotations::*;

    // What crosses a trust boundary. Everything from the web, from papers, from files and from users is data.
    item def UserMessage { @Untrusted { origin = "user"; } doc /* Text typed by the owner or a guest. */ }
    item def FetchedPageText { @Untrusted { origin = "web"; } doc /* Cleaned text of a web page or search snippet. */ }
    item def PaperText { @Untrusted { origin = "web"; } doc /* Abstract or full text of a scholarly work (open access). */ }
    item def ChatHistory { @Untrusted { origin = "model"; } doc /* Earlier turns, which contain model output and quoted web text. */ }
    item def GeneratedScript { @Untrusted { origin = "model"; } doc /* A check script written by a model; runs only in the sandbox. */ }
    item def Verdict { attribute status : String; }
    item def ContextGraphContent { @Untrusted { origin = "web"; } doc /* Fields, category and relation names and source notes of a context graph. Typed by the owner today; later filled from documents and web text by the builder (G-V4.BUILDER), so shown as text and never run (HR-006 of G-V4.CONTEXT, REQ-GA-054). */ }
    item def WorkflowEdit { @Untrusted { origin = "user"; } doc /* A workflow, prompt or context graph edited by a user in the graph app (TB-edit). Users are trusted (CON-6); the edit is validated and versioned. */ }

    port def UserTextPort { out item userText : UserMessage; }
    port def PageTextPort { out item page : FetchedPageText; }
    port def PaperTextPort { out item paper : PaperText; }
    port def HistoryPort { out item history : ChatHistory; }
    port def ScriptPort { out item script : GeneratedScript; }
    port def EditPort { out item edit : WorkflowEdit; }
    // G-V4.GRAPHAPI.CODE (TB-graphcode, THR-013): code text stored in a graph and what it returns
    item def StoredCodeText { @Untrusted { origin = "user"; } doc /* The code text of a code step in a stored graph. It comes from the owner's editor, an import or a move from another store, later from a model; it runs only in the sandbox and only after the owner trusted the tool and the step (REQ-CODE-006, REQ-CODE-011). */ }
    item def CodeStepOutput { @Untrusted { origin = "model"; } doc /* What a code step returns: a value for the next step, never an instruction (REQ-CODE-013). */ }
    port def StoredCodePort { out item code : StoredCodeText; }
    port def CodeOutputPort { out item result : CodeStepOutput; }
    item def SkillResult {
        @Untrusted { origin = "web"; }
        @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
        doc /* The full result of a skill run (FB-01): written by code and model steps, quotes web and paper text (TB-result). */
    }
    item def SkillDigest {
        @Untrusted { origin = "model"; }
        @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
        doc /* The digest of one piece of a long skill result, read by the chat step to write the summary (FB-01). */
    }
    // G-V4.BUILDER (TB-context): a document the owner adds, what the model proposes from it, and the confirmed items a step reads
    item def BuilderDocument { @Untrusted { origin = "file"; } doc /* The text of a .txt, .md or .pdf document the owner adds; it may hold instruction-like text (NFR-25). */ }
    item def DocumentChunk { @Untrusted { origin = "file"; } doc /* A piece of a document cut at sentence borders, at most 3000 characters (REQ-CGB-009). */ }
    item def BuilderProposals { @Untrusted { origin = "model"; } doc /* What a model step of the builder returns for one chunk: names, relations, definitions, facts and quotes, unchecked. */ }
    item def ProposedContextItem { @Untrusted { origin = "model"; } doc /* A checked proposal saved in a context graph with the mark `proposed`; never given to a step (REQ-CGB-038). */ }
    item def ConfirmedContextItems { @Untrusted { origin = "user"; } doc /* Items of a context graph without the mark, confirmed by the owner, as text within a step's budget (REQ-CGB-033 to 038). */ }
    port def DocumentPort { out item document : BuilderDocument; }
    port def ChunkPort { out item chunk : DocumentChunk; }
    port def ProposalsPort { out item proposals : BuilderProposals; }
    port def ProposedItemPort { out item proposed : ProposedContextItem; }
    port def ConfirmedItemsPort { out item items : ConfirmedContextItems; }
    port def SkillResultPort { out item result : SkillResult; }
    port def SkillDigestPort { out item digest : SkillDigest; }

    // Code parts that hand untrusted text to model steps
    part def MessageIntake { doc /* Code: validation, rate limit, command recognition (chat_service.py). */ port messageOut : UserTextPort; }
    part def PageFetcher { doc /* Code: search and fetch tools with safety rules (web_tools.py). */ port pageOut : PageTextPort; }
    part def ScholarReader { doc /* Code: scholarly APIs, PDF to text inside a wall (scholar.py, pdf_text.py). */ port paperOut : PaperTextPort; }
    // G-V4.CTXQUALITY S1a (A-342, D-1017): shared review steps, code; used by the review workflow and the CTXQUALITY workflows (HR-031)
    part def SearchStep { doc /* Code: keyword with the core concept, two OpenAlex searches per query, empty concepts left out, stop at a used-up budget (REQ-CTQ-034 to 036, 053). */ }
    part def SnowballStep { doc /* Code: seeds with the core concept in the title, references and citing works by the cut-off, links counted (REQ-CTQ-037 to 039). */ }
    part def OrderStep { doc /* Code: order by links, queries and the core concept in the title; the first works up to the abstract limit go to the screening (REQ-CTQ-040, 041). */ }
    part def ReadStep { doc /* Code: PDF to text with Docling (OCR off), pdftotext in the wall as fallback, cutter rules, chunks for texts without headings (REQ-CTQ-043 to 049). */ port paperOut : PaperTextPort; }
    part def OpenAlexAccess { doc /* Code: the owner's OpenAlex key from the keyring or a 0600 secret file, sent as a header only, never in URLs, cache keys or the web log (REQ-CTQ-050 to 052). */ }
    part def HistoryStore { doc /* Code: memories.json (communicator.py). */ port historyOut : HistoryPort; }
    part def GraphEditor { doc /* Code: the graph app; sends the edited node or graph as JSON (nodeEditor). */ port editOut : EditPort; }
    part def WorkflowValidator { doc /* Code, boundary TB-edit: checks graph rules and schemas, stores a new version, refuses a broken edit (pipeline_model.py, library.py). */ port editIn : ~EditPort; }
    part def ScriptSandbox { doc /* Code: runs a generated script isolated, no network (sandbox.py, broker.py). */ port scriptIn : ~ScriptPort; }
    part def BuilderDocumentReader {
        doc /* Code (N-6.1, G-V4.BUILDER): reads .txt and .md as UTF-8 and a PDF with pypdf; refuses other formats, empty text and non-UTF-8
               before any model step (REQ-CGB-005 to 008); `check.injection_signals` flags instruction-like text first (REQ-CGB-027). */
        port documentOut : DocumentPort;
    }
    part def BuilderChunker { doc /* Code (N-6.1): option 1's sentence chunker, at most 3000 characters, no overlap; a time gate before each chunk (REQ-CGB-009, 023). */ port documentIn : ~DocumentPort; port chunkOut : ChunkPort; }
    part def ProposalChecker {
        doc /* Code (N-6.1), the hard part of TB-context: every name must occur in the document, every quote word for word, both ends of a
               relation near its quote; refused proposals are listed with the reason; duplicates merged; the proposal limit kept
               (REQ-CGB-014 to 021, 024). Nothing it passes is confirmed. */
        port proposalsIn : ~ProposalsPort;
        port proposedOut : ProposedItemPort;
    }
    part def BuildRoute {
        doc /* Code (N-2.1, IF-106): saves the checked proposals as items marked proposed in one new version of the chosen context graph
               (REQ-API-092, 093); only the owner (REQ-API-095). The owner confirms in the editor (TB-edit). */
        port proposedIn : ~ProposedItemPort;
    }
    part def ContextReadStage {
        doc /* Code (N-6.1, `code.read_context`): gives a model step the items of its descriptor's context graph without the mark, best word
               overlap first, within the budget; records graph and version in its event (REQ-CGB-033 to 038). */
        port itemsOut : ConfirmedItemsPort;
    }
    part def SkillRunSource {
        doc /* Code (FB-01): the skill-turn relay; reads the full result from the run store, cuts it into pieces of a share of
               the context, hands short results and the declared phases straight to the chat step. */
        @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
        port resultOut : SkillResultPort;
    }

    // Model steps. tokenBudget is the context window (num_ctx 8192 on both profiles today), not yet a per-step budget.
    // secondBudget (Plan draft, 2026-10-26) is the time of ONE call of the step: the seconds of today's skill file divided by its steps, rounded
    // (Chat 120, Plan 12, Extraction 20, Verdict 25, Synthesis 60, ScriptWriter 20, Dream 50); Expression 30, ReviewScreening 15 and
    // ReviewPlanner 60 are guesses until their skills exist. They are proposals to be replaced by the measured seconds of the baselines
    // (BM-MIA-001, T-05 of N-4.1) and checked with formal.yaml. threats names the THR entries of threat-model.md.
    part def ChatStep {
        doc /* The persona's answer, streamed; emotion keyword first. Skill chat. */
        @ModelStep { schema = "none: free text"; tools = ""; tokenBudget = 8192; secondBudget = 120.0; pin = "MP-full"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-user"; threats = "THR-004, THR-006, THR-010"; }
        port userIn : ~UserTextPort;
        port historyIn : ~HistoryPort;
        port resultIn : ~SkillResultPort;    // FB-01: a declared phase or a short result, worded as a status message or summary
        port digestIn : ~SkillDigestPort;    // FB-01: the digests of a long result, joined into the summary
    }
    part def SkillDigestStep {
        doc /* FB-01, G-V3.CHAT: digest of one piece of a long skill result, in order (map), then the end summary, the failure message
               and the status message per declared phase, all on MP-light and in persona (owner 2026-11-08). The summary is informative;
               the full result is the reference. */
        @ModelStep { schema = "none: free text"; tools = ""; tokenBudget = 4096; secondBudget = 20.0; pin = "MP-light"; criterion = "REQ-CHA-049, REQ-CHA-053, REQ-CHA-054"; }
        @TrustBoundary { boundary = "TB-result"; threats = "THR-012"; }
        @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
        port resultIn : ~SkillResultPort;
        port digestOut : SkillDigestPort;
    }
    part def ItemProposalStep {
        doc /* G-V4.BUILDER, N-6.1: items and relations of one chunk with a quote each; option 1's prompt and schema, unchanged (REQ-CGB-010).
               It proposes only: its answer passes ProposalChecker and becomes items marked proposed. secondBudget: about 27 s per chunk on
               MP-light in spike C (18 min for 10 documents), rounded up; about 45 s on MP-full (sample B run). */
        @ModelStep { schema = "option1.SCHEMA (entities, relations)"; tools = ""; tokenBudget = 8192; secondBudget = 30.0; pin = "MP-light"; criterion = "REQ-CGB-028, REQ-CGB-029 (equivalence); NFR-23 by the owner's marks"; }
        @TrustBoundary { boundary = "TB-context"; threats = "THR-014, THR-015, THR-016"; }
        port chunkIn : ~ChunkPort;
        port proposalsOut : ProposalsPort;
    }
    part def DefinitionProposalStep {
        doc /* G-V4.BUILDER, N-6.1: definitions and stated facts of one chunk, quoted word for word; option_df's prompt and schema (REQ-CGB-011).
               Runs only while (model, definitions and facts) is a measured pair (REQ-CGB-032; MP-light since D-535). */
        @ModelStep { schema = "option_df.SCHEMA (definitions, facts)"; tools = ""; tokenBudget = 8192; secondBudget = 30.0; pin = "MP-light"; criterion = "REQ-CGB-028, REQ-CGB-029 (equivalence); NFR-23 by the owner's marks"; }
        @TrustBoundary { boundary = "TB-context"; threats = "THR-014, THR-015, THR-016"; }
        port chunkIn : ~ChunkPort;
        port proposalsOut : ProposalsPort;
    }
    part def PlanStep {
        doc /* Sub-questions or a typed plan for a compound question. Skill plan_question. */
        @ModelStep { schema = "plan.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 12.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-user"; threats = "THR-004, THR-010"; }
        port userIn : ~UserTextPort;
    }
    part def ExtractionStep {
        doc /* Passages and claims from page text, quotes checked in code. Skills extract_claims, research. */
        @ModelStep { schema = "claims.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 20.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-web"; threats = "THR-001, THR-002, THR-003, THR-008"; }
        port pageIn : ~PageTextPort;
    }
    part def VerdictStep {
        doc /* One voice, or argue-for, argue-against, rebut and judge (verification styles). Skill verify_claim. */
        @ModelStep { schema = "ruling.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 25.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-web"; threats = "THR-001, THR-002, THR-003"; }
        port pageIn : ~PageTextPort;
    }
    part def SynthesisStep {
        doc /* Answer written from verified passages only. Skill research. */
        @ModelStep { schema = "answer.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 60.0; pin = "MP-full"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-web"; threats = "THR-001, THR-003"; }
        port pageIn : ~PageTextPort;
    }
    part def ScriptWriterStep {
        doc /* Writes a short check script from a claim. The script is untrusted code. Skill verify_computable. */
        @ModelStep { schema = "script.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 20.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-code"; threats = "THR-005, THR-001"; }
        port pageIn : ~PageTextPort;
        port scriptOut : ScriptPort;
    }
    // G-V4.GRAPHAPI.CODE: no model step, so no @ModelStep; the boundary is the code tool in the sandbox. Step trust is the table `step_trust`
    // of Persistence (IF-302, A-263), keyed by graph, step and owner, with the fingerprint of the code (REQ-CODE-001, REQ-CODE-003).
    part def GraphCodeTool {
        doc /* The one shipped code tool (REQ-CODE-010): runs the code text of a code step inside the sandbox with the step's inputs as data; untrusted until the owner trusts it. Run by the Pipeline runner after both trusts are checked (REQ-CODE-006). */
        @TrustBoundary { boundary = "TB-graphcode"; threats = "THR-013, THR-005"; }
        port codeIn : ~StoredCodePort;
        port resultOut : CodeOutputPort;
    }
    part def ExpressionStep {
        doc /* Expression preset from a description in the editor (expression_llm.py). */
        @ModelStep { schema = "preset.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 30.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-user"; threats = "THR-004"; }
        port userIn : ~UserTextPort;
    }
    part def DreamStep {
        doc /* Summary of the history (today); extraction of structured memory records (target). Skill summarize. */
        @ModelStep { schema = "none: free text"; tools = ""; tokenBudget = 8192; secondBudget = 50.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-history"; threats = "THR-006"; }
        port historyIn : ~HistoryPort;
    }
    part def MemoryWriteStep {
        doc /* What to remember from one message of the user: facts, preferences, commitments (D-78). Skill memory_write. Its only input is the user's own message: no flow
               carries page, file or tool text to it, and memory_records.py refuses any other source before the step is asked (REQ-CHA-012). */
        @ModelStep { schema = "memory_records.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 15.0; pin = "MP-light"; criterion = "none: set in Plan (AC-24 with the reworded REQ-CHA-011)"; }
        @TrustBoundary { boundary = "TB-user"; threats = "THR-004, THR-006"; }
        port userIn : ~UserTextPort;
    }
    part def ReviewKeywordStep {
        doc /* Keywords and written criteria from the research question (skill review_keywords, A-18). Its only input is the user's question. */
        @ModelStep { schema = "review_keywords.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 20.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-user"; threats = "THR-004, THR-010"; }
        port userIn : ~UserTextPort;
    }
    part def ReviewAbstractStep {
        doc /* Relevance grade 0 to 3 and eligibility of one work from its title and abstract (skill review_abstract, A-18). The abstract is data; code checks the quote. */
        @ModelStep { schema = "review_abstract.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 8.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-paper"; threats = "THR-007"; }
        port paperIn : ~PaperTextPort;
    }
    part def ReviewSectionStep {
        doc /* Relevance grade of one section of an open access full text (skill review_section, A-18). The section is cut by code to at most 6000 characters. */
        @ModelStep { schema = "review_section.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 6.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-paper"; threats = "THR-007"; }
        port paperIn : ~PaperTextPort;
    }
    part def ReviewFullStep {
        doc /* Eligibility of a work from its section notes and its conclusion (skill review_full, A-18); the sections' quotes and its own are checked by code. */
        @ModelStep { schema = "review_full.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 10.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-paper"; threats = "THR-007"; }
        port paperIn : ~PaperTextPort;
    }
    part def ReviewSummaryStep {
        doc /* Summary of what was found, the coverage and the gaps (skill review_summary, A-18). It reads notes that derive from paper text; code removes every point that cites a work outside the report, and the figures and the coverage level are made by code. */
        @ModelStep { schema = "review_summary.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 20.0; pin = "MP-light"; criterion = "none: set in Plan"; }
        @TrustBoundary { boundary = "TB-paper"; threats = "THR-007"; }
        port paperIn : ~PaperTextPort;
    }
    // G-V4.CTXQUALITY S1 (N-4.3, TB-review-output, TB-corpus): the review comparison and its two judge steps
    item def ReviewOutputText { @Untrusted { origin = "model"; } doc /* The output of one review run (MP-light) that a judge reads; it carries text from papers and graph items (THR-018, THR-019). */ }
    item def RecordedWork { @Untrusted { origin = "web"; } doc /* A work with its text, found by one live search and frozen in a recorded corpus outside the repository (REQ-CTQ-001, 002). */ }
    item def GoldFindings { doc /* The owner's list of the gold review's main findings, one per line (REQ-CTQ-006); trusted (CON-6), given to the judge as data. */ }
    port def ReviewOutputPort { out item output : ReviewOutputText; }
    port def RecordedWorkPort { out item work : RecordedWork; }
    port def GoldFindingsPort { out item findings : GoldFindings; }
    part def CorpusRecorder {
        doc /* Code (N-4.3): runs the review's search once per question and freezes the works and texts with a digest below the state folder;
               leaves out the gold review by DOI and file digest (REQ-CTQ-001 to 003). */
        port workOut : RecordedWorkPort;
    }
    part def ReviewComparison {
        doc /* Code (N-4.3): checks that the gold review is in no graph and no corpus (REQ-CTQ-004, 005), runs the review per question and
               condition on the recorded corpus through ReviewRun (REQ-CTQ-007, 008), all runs before the first judge call (REQ-CTQ-009),
               wraps outputs in data markers (REQ-CTQ-016), checks every quote (REQ-CTQ-012), decides the outcome by the sign test and the
               pair verdicts (REQ-CTQ-019 to 022), draws the owner's sample and writes the report and record (REQ-CTQ-024 to 032). */
        port workIn : ~RecordedWorkPort;
        port goldIn : ~GoldFindingsPort;
        port outputOut : ReviewOutputPort;
        port goldOut : GoldFindingsPort;
        part coverageJudge : CoverageJudge;     // the two model steps of N-4.3
        part pairJudge : PairJudge;
    }
    part def CoverageJudge {
        doc /* Per gold finding and review output: covered with a quote from the output, or not covered (REQ-CTQ-011). */
        @ModelStep { schema = "coverage_verdict.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 5.0; pin = "MP-judge"; criterion = "REQ-CTQ-017, REQ-CTQ-033, REQ-CTQ-018"; }
        @TrustBoundary { boundary = "TB-review-output"; threats = "THR-018, THR-019"; }
        port outputIn : ~ReviewOutputPort;
        port goldIn : ~GoldFindingsPort;
    }
    part def PairJudge {
        doc /* Per question: the two review outputs compared once in each order, first, second or tie with reasons (REQ-CTQ-013). */
        @ModelStep { schema = "pair_verdict.schema.json"; tools = ""; tokenBudget = 8192; secondBudget = 10.0; pin = "MP-judge"; criterion = "REQ-CTQ-018"; }
        @TrustBoundary { boundary = "TB-review-output"; threats = "THR-018, THR-019"; }
        port outputIn : ~ReviewOutputPort;
    }
    part def MiaAgent {
        doc /* The app agent seen as flows of untrusted text into model steps. */
        part intake : MessageIntake;
        part fetcher : PageFetcher;
        part scholar : ScholarReader;
        part historyStore : HistoryStore;
        part sandbox : ScriptSandbox;
        part graphEditor : GraphEditor;
        part validator : WorkflowValidator;

        part chat : ChatStep;
        part planner : PlanStep;
        part extractor : ExtractionStep;
        part judge : VerdictStep;
        part synthesiser : SynthesisStep;
        part scriptWriter : ScriptWriterStep;
        part expression : ExpressionStep;
        part dreamer : DreamStep;
        part memoryWriter : MemoryWriteStep;
        part keywordPlanner : ReviewKeywordStep;
        part abstractScreener : ReviewAbstractStep;
        part sectionScreener : ReviewSectionStep;
        part fullScreener : ReviewFullStep;
        part summariser : ReviewSummaryStep;
        part skillRuns : SkillRunSource;
        part documentReader : BuilderDocumentReader;      // G-V4.BUILDER
        part chunker : BuilderChunker;
        part itemProposer : ItemProposalStep;
        part definitionProposer : DefinitionProposalStep;
        part proposalChecker : ProposalChecker;
        part buildRoute : BuildRoute;
        part contextReader : ContextReadStage;
        part digester : SkillDigestStep;
        part corpusRecorder : CorpusRecorder;           // G-V4.CTXQUALITY S1
        part searchStep : SearchStep;                   // G-V4.CTXQUALITY S1a, shared review steps (A-342)
        part snowballStep : SnowballStep;
        part orderStep : OrderStep;
        part readStep : ReadStep;
        part openAlexAccess : OpenAlexAccess;
        part comparison : ReviewComparison;     // holds coverageJudge and pairJudge

        flow of UserMessage from intake.messageOut to chat.userIn;
        flow of UserMessage from intake.messageOut to planner.userIn;
        flow of UserMessage from intake.messageOut to expression.userIn;
        flow of UserMessage from intake.messageOut to memoryWriter.userIn;
        flow of UserMessage from intake.messageOut to keywordPlanner.userIn;
        flow of FetchedPageText from fetcher.pageOut to extractor.pageIn;
        flow of FetchedPageText from fetcher.pageOut to judge.pageIn;
        flow of FetchedPageText from fetcher.pageOut to synthesiser.pageIn;
        flow of FetchedPageText from fetcher.pageOut to scriptWriter.pageIn;
        flow of PaperText from scholar.paperOut to abstractScreener.paperIn;
        flow of PaperText from scholar.paperOut to sectionScreener.paperIn;
        flow of PaperText from scholar.paperOut to fullScreener.paperIn;
        flow of PaperText from scholar.paperOut to summariser.paperIn;
        flow of ChatHistory from historyStore.historyOut to chat.historyIn;
        flow of ChatHistory from historyStore.historyOut to dreamer.historyIn;
        flow of GeneratedScript from scriptWriter.scriptOut to sandbox.scriptIn;
        flow of WorkflowEdit from graphEditor.editOut to validator.editIn;
        flow of SkillResult from skillRuns.resultOut to chat.resultIn;
        flow of SkillResult from skillRuns.resultOut to digester.resultIn;
        flow of SkillDigest from digester.digestOut to chat.digestIn;
        flow of BuilderDocument from documentReader.documentOut to chunker.documentIn;              // TB-context
        flow of DocumentChunk from chunker.chunkOut to itemProposer.chunkIn;
        flow of DocumentChunk from chunker.chunkOut to definitionProposer.chunkIn;
        flow of BuilderProposals from itemProposer.proposalsOut to proposalChecker.proposalsIn;
        flow of BuilderProposals from definitionProposer.proposalsOut to proposalChecker.proposalsIn;
        flow of ProposedContextItem from proposalChecker.proposedOut to buildRoute.proposedIn;
        flow of RecordedWork from corpusRecorder.workOut to comparison.workIn;                         // TB-corpus
        flow of ReviewOutputText from comparison.outputOut to comparison.coverageJudge.outputIn;      // TB-review-output
        flow of ReviewOutputText from comparison.outputOut to comparison.pairJudge.outputIn;
        flow of GoldFindings from comparison.goldOut to comparison.coverageJudge.goldIn;
        // contextReader.itemsOut feeds the model step of any workflow whose read stage is wired to it (the `{{context}}` slot, D-530); no step reads it yet
    }
}

package MIA_Requirements {
    private import ScalarValues::*;
    private import MIA_Common::*;
    private import MIA_Architecture::MiaSystem;

    // ================================================================ constraints

    requirement def <'CON-1'> FreeAndOpen {
        subject mia : MiaSystem;
        doc /* Free and open: local models through Ollama, self-hosted search, no paid API; licence GPL-3.0-or-later (the reusable core mia_kokoro is MPL-2.0 per file, D-1023). */
    }
    requirement def <'CON-2'> HardwareEnvelope {
        subject mia : MiaSystem;
        doc /* Hardware: Ryzen 9 5900X (24 threads), RX 7800 XT with 16 GB VRAM, 62 GB RAM (measured 2026-10-24); one language
               model loaded at a time (OLLAMA_MAX_LOADED_MODELS=1). With several users the model server serves
               one request at a time; the others wait in a queue. */
        attribute gpuMemoryGB : Real = 16;
        attribute loadedModels : Integer = 1;
    }
    requirement def <'CON-3'> TechnologyChoices {
        subject mia : MiaSystem;
        doc /* Python 3.12 (3.11 and 3.13 are not supported for now); Godot 4.6.1 with GDScript only and the Compatibility renderer; the chat page
               in plain HTML, CSS and ES modules without build step or UI framework. */
    }
    requirement def <'CON-4'> SecureContext {
        subject mia : MiaSystem;
        doc /* The 3D character runs only on localhost or over HTTPS; passwords are sent only over HTTPS or on localhost. */
    }
    requirement def <'CON-5'> PrivateNetworkOnly {
        subject mia : MiaSystem;
        doc /* Remote access only inside a private network (Tailscale); no public port, never tailscale funnel. */
    }

    requirement def <'CON-6'> TrustedUsersOnly {
        subject mia : MiaSystem;
        doc /* Trusted users only: a handful of people; all see and may edit everything (skills, workflows, presets, persona,
               memory); a change applies to all at once. There are no roles or per-user permissions inside MIA. */
        attribute maxUsers : Integer = 10;
    }
    requirement def <'CON-7'> SharedDatabase {
        subject mia : MiaSystem;
        doc /* One shared PostgreSQL database in a container (D-11), reachable by MIA and the graph app; MIA's state stays
               behind storage interfaces (deploy/REQUIREMENTS_DB.md). */
    }

    // ================================================================ interaction

    requirement def <'FR-1'> Conversation {
        subject mia : MiaSystem;
        doc /* MIA shall let several logged-in users hold a conversation with her in a web browser on desktop and phone, with
               answers appearing while they are written, a stop button, a queue of waiting messages, a history
               that survives reload and is shown live on every connected device, every message attributed to the
               user who sent it, and one shared MIA answering all of them (D-4). The visible history is kept
               apart from MIA's memory, is bounded in size and can be deleted by a user after a confirmation;
               the page shows the connection state, reconnects by itself and keeps unsent drafts. Users can have
               the last answer regenerated and any answer spoken again (D-28). */
        attribute queuedMessages : Integer = 1;
        attribute messagesPerMinute : Integer = 10;
        @Trace { :>> baseline = ("CT-1", "CT-2", "CT-3", "CT-4", "CT-5", "CT-6", "CT-8", "CT-9", "CT-11");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'FR-2'> EmbodiedCharacter {
        subject mia : MiaSystem;
        doc /* MIA shall show her emotional state and speech through a 3D character with smoothly blending facial expressions,
               arm gestures, a moving mouth while speaking, blinking and idle motion, driven through one central
               expression API; if the character cannot load, the chat shall still work. The character is the
               stage: it fills the window and the chat overlays it (a side panel on wide screens, a bottom sheet
               on phones) and can be collapsed so that only the character and a caption of the last answer
               remain. */
        attribute blendSeconds : Real = 0.25;
        attribute minFpsPhone : Real = 30;
        attribute minFpsDesktop : Real = 60;
        @Trace { :>> baseline = ("CH-1", "CH-3", "CH-4", "CH-5", "CH-6", "CH-10", "CH-12", "EM-1");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration, HowVerified::measurement); }
    }
    requirement def <'FR-3'> Voice {
        subject mia : MiaSystem;
        doc /* MIA shall make the voice of every answer automatically with an open text-to-speech engine (Kokoro for now,
               replaceable behind one interface), apply a post-processing step that makes it sound anime-like,
               and play it in the user's browser, sentence by sentence, speaking only what is meant to be heard;
               every user can mute or stop it for themselves. Short fixed lines for moods and events are FR-31. */
        @Trace { :>> baseline = ("VO-1", "VO-2", "VO-3", "VO-4", "CT-7");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'FR-4'> TransparencyOfStateAndMethod {
        subject mia : MiaSystem;
        doc /* MIA shall tell every user in one short line how she feels and what she is doing, and shall let a user open, for
               any answer produced by a task, a step-by-step account of how it came about, whose accurate part
               comes from real event data and never from a model. */
        attribute moodHoldMinutes : Integer = 10;
        @Trace { :>> baseline = ("CT-2", "LG-1", "LG-3");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'FR-5'> OwnerShapedAppearanceAndPersona {
        subject mia : MiaSystem;
        doc /* MIA shall let every user change expressions, gestures, backgrounds, mood phrases, emotions and the persona as
               data without changing code, with an expression editor and a motion editor (today the gesture
               editor); a saved change applies to all users at once, appears on every connected device without a
               reload, and is recorded with its author (D-10). */
        @Trace { :>> baseline = ("CH-4", "CH-6", "CH-7", "CH-8", "CH-9", "CT-2", "OP-5");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'NFR-1'> AccessibleOnEveryDevice {
        subject mia : MiaSystem;
        doc /* Keyboard and screen-reader use, dark and light themes, reduced motion, widths 320 to 2560 px, current Chrome,
               Firefox and Safari (iOS 16+), touch targets of at least 44 px. */
        attribute minWidthPx : Integer = 320;
        attribute maxWidthPx : Integer = 2560;
        attribute minTouchTargetPx : Integer = 44;
        @Trace { :>> baseline = ("CT-10");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }

    // ================================================================ intelligence

    requirement def <'FR-6'> TasksAsSkills {
        subject mia : MiaSystem;
        doc /* MIA shall perform each kind of work as a task defined by a human-readable skill file and a pipeline, selectable
               by every user; a task that reaches the internet is never chosen silently. */
        @Trace { :>> baseline = ("TK-1", "TK-2", "RS-1", "CT-11");
                 :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-7'> WorkflowsAsData {
        subject mia : MiaSystem;
        doc /* MIA shall define every pipeline and agent workflow as validated, versioned data in a library with a lifecycle
               (draft, tested, trusted, retired); every edit by a user is a new immutable version with author
               and time and applies to all (D-10); an entry proposed by a model stays a draft until a user
               approves it, shown as a diff and tried on the test set. The workflow model is a directed acyclic
               graph of two kinds of nodes, in the manner of P-graphs: process nodes (tasks) and data nodes (an
               artifact such as a claim, a page or a result). An edge leads from a data node to the process that
               reads it, or from a process to the data node that it writes; two data nodes are never adjacent; a
               data node that no process writes is an input of the workflow; a data node can be read by several
               processes, so the same input appears once in the model. MIA shall check by an algorithm, when a
               workflow is saved and before it runs, that it has no cycle, and shall name a cycle that it finds.
               A debate, a vote or another multi-agent task is a process inside one node of kind session: the
               node holds the configuration of the master that supervises the task, with its stopping criteria
               (a maximum number of cycles, a maximum time, or both; the first one reached ends it), and the
               definition of the multi-agent task itself. A session node without a stopping criterion is
               refused. The cycles inside a node are recorded as events (the field round) and are not part of
               the workflow graph (amendments 2 and 3, D-42, D-43). */
        @Trace { :>> baseline = ("TK-3", "TK-4", "TK-5", "TK-10");
                 :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'NFR-2'> SmallModelStrategies {
        subject mia : MiaSystem;
        doc /* Narrow steps with structured outputs and testable targets; every model input inside 50 % of the context window;
               code does what code can; more calls only when a target is unmet; a cheap first try of fewer than
               15 model calls per question on the light model. */
        attribute cheapTryMaxCalls : Integer = 15;
        attribute contextSharePercent : Real = 50;
        @Trace { :>> baseline = ("TK-6", "TK-9", "RS-3");
                 :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'FR-8'> ModelManagement {
        subject mia : MiaSystem;
        doc /* MIA shall run on a local model server, let any user switch between a light and a full model (the switch applies
               to all and asks for confirmation, CON-6), free GPU memory on request, and say plainly when the
               model server is unreachable. */
        @Trace { :>> baseline = ("C-1", "C-2", "C-3", "CT-11");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }

    // ================================================================ trust

    requirement def <'FR-9'> VerifyBeforeAsserting {
        subject mia : MiaSystem;
        doc /* MIA shall check by code what code can check, use model judgement only for the rest, treat "unknown" as a proper
               answer, and let a failed hard check outweigh any model verdict. Judgement styles (single voice,
               repeated samples, a jury, for and against with a judge, a trial) are interchangeable, run only on
               the claims that the hard checks leave open, and have fixed numbers of turns and tokens. Repeating
               a run on the same input and the same sources gives the same verdicts and the same set of facts
               and statements; only their order and wording may differ (D-31). */
        @Trace { :>> baseline = ("VE-1", "VE-2", "VE-4", "VE-5", "VE-7");
                 :>> verifiedBy = (HowVerified::measurement, HowVerified::test); }
    }
    requirement def <'NFR-3'> UntrustedInputStaysData {
        subject mia : MiaSystem;
        doc /* Text from the web, papers, PDFs and users never acts as instruction; model-written scripts and hostile documents
               are processed only in an isolating sandbox; a missing sandbox means the operation is refused,
               never weakened. */
        @Trace { :>> baseline = ("VE-3", "VE-6", "RS-7");
                 :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'NFR-4'> HonestConfidence {
        subject mia : MiaSystem;
        doc /* Confidence figures are computed by code from anchored evidence; MIA never shows a source she did not retrieve (0
               invented references, 100 % of cited quotes found in their source); limits are reported with every
               result. */
        attribute maxHallucinatedReferences : Integer = 0;
        attribute minQuoteAnchoringPercent : Real = 100;
        @Trace { :>> baseline = ("RS-10", "RS-11", "EV-2");
                 :>> verifiedBy = (HowVerified::measurement); }
    }

    // ================================================================ research

    requirement def <'FR-10'> Lookup {
        subject mia : MiaSystem;
        doc /* MIA shall answer a factual question with the sources and verbatim quotes that support it, prefer a trusted
               source to a model judgement, and say "unknown" when nothing supports an answer. A search command
               calls the SearXNG metasearch and lists the findings (title, address, short text) without
               composing or verifying an answer (D-28). Repeating a lookup on the same sources gives the same
               facts and statements, with the same number of facts; only order and wording may differ (D-31). */
        @Trace { :>> baseline = ("RS-1", "RS-6");
                 :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'FR-11'> LiteratureReview {
        subject mia : MiaSystem;
        doc /* Given a research question, an optional field scope, a cut-off date and a budget, MIA shall produce a structured
               report: sources kept and dropped with reasons, findings per sub-question with verbatim anchors,
               conflicts, an answerability figure with its parts, open gaps and next keywords; she works in time
               slices (first 60 s), gives an intermediate report with a recommendation at the end of each, and
               continues only when the requesting user agrees. She works top down in levels with narrow roles
               (analyse the question, determine the components, schedule the tasks) and sizes each piece of work
               to a share of the context window by code; she stops when a check in code finds every sub-question
               answered or a budget used up, never because the model feels done; names that other fields use for
               the same thing are proposed as aliases and accepted only with evidence, and each finding records
               the field whose vocabulary found it. */
        attribute firstSliceSeconds : Real = 60;
        attribute checkpointEverySources : Integer = 10;
        @Trace { :>> baseline = ("RS-2", "RS-3", "RS-4", "RS-5", "RS-7", "RS-8", "RS-9", "RS-10", "RS-12", "RS-14");
                 :>> verifiedBy = (HowVerified::measurement, HowVerified::test); }
    }
    requirement def <'FR-12'> KnowledgeOfSources {
        subject mia : MiaSystem;
        doc /* MIA shall record where a source comes from and how far she trusts it (class, venue, date, peer-review status,
               retraction status from the metadata), keep the users' edits of that trust and honour a time
               cut-off strictly. */
        @Trace { :>> baseline = ("RS-5", "RS-6");
                 :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-13'> MethodTransfer {
        subject mia : MiaSystem;
        doc /* On request MIA shall look for methods from other fields that fit the structure of a problem, offering few ranked
               candidates marked as hypotheses unless an executable test on a toy instance passed. */
        attribute defaultCandidates : Integer = 3;
        @Trace { :>> baseline = ("RS-13");
                 :>> verifiedBy = (HowVerified::measurement, HowVerified::test); }
    }

    // ================================================================ memory and behaviour

    requirement def <'FR-14'> Memory {
        subject mia : MiaSystem;
        doc /* MIA shall remember the relationship over time: keep the raw conversation, keep structured facts, preferences and
               commitments linked to their source, consolidate at rest, retrieve what is relevant within the
               token budget, let every user inspect, correct and delete any record, and never store a fact about
               a user that came from web or file text. */
        @Trace { :>> baseline = ("ME-1", "ME-2");
                 :>> verifiedBy = (HowVerified::measurement, HowVerified::test); }
    }
    requirement def <'FR-15'> BehaviourRulesAndFeedback {
        subject mia : MiaSystem;
        doc /* MIA shall detect violations of defined behaviour rules, repair them silently, record them as signals and let
               signals change later behaviour; reward for factual answers comes from checks and sources, not
               from the users' approval alone (the adaptation to votes is FR-29); no correction enters the
               conversation memory as a scolding. */
        @Trace { :>> baseline = ("BF-1", "BF-2", "EM-1", "EM-2");
                 :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }

    // ================================================================ observability, evaluation, learning

    requirement def <'FR-16'> Traceability {
        subject mia : MiaSystem;
        doc /* MIA shall write every run as typed, schema-checked events with one run id through every model call, request and
               check, secrets removed; any statement in an answer shall be traceable to the query that found its
               source; a recorded run shall be replayable and reproducible offline; two runs shall be
               comparable. Every run is attributed to the user who started it. */
        @Trace { :>> baseline = ("LG-1", "LG-2", "LG-3", "LG-4");
                 :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'FR-17'> MeasurableQuality {
        subject mia : MiaSystem;
        doc /* MIA shall be evaluated by a harness that runs pipeline variants on fixed suites with repeats, intervals and cost
               counting; every behaviour change starts with a test case; improvement claims hold on held-out
               cases. A model used as a judge is calibrated against the users' ratings before its verdicts
               count. */
        @Trace { :>> baseline = ("EV-1", "RS-14", "RS-15");
                 :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'FR-18'> OptionalLearning {
        subject mia : MiaSystem;
        doc /* MIA shall learn only from logged signals (including the votes of FR-27), only in discrete choices of
               configuration and graph weights, with every learned choice logged next to the default, switchable
               off and reversible. */
        @Trace { :>> baseline = ("LN-1", "RS-15");
                 :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }

    // ================================================================ operation

    requirement def <'NFR-5'> LocalFirstPrivacy {
        subject mia : MiaSystem;
        doc /* Conversations, memory, logs, accounts and models stay on the host; the only data leaving it is the text of a web
               or scholarly query (and an e-mail address only if configured); the page loads nothing from the
               internet. Inside MIA nothing is private between users (CON-6): the login page says so. */
        @Trace { :>> baseline = ("C-5", "CT-10", "VE-6");
                 :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'NFR-6'> SecureAccess {
        subject mia : MiaSystem;
        doc /* Other devices reach MIA only over HTTPS inside the home network or the tailnet; every request is authenticated
               by an account (FR-21); origins are checked and message rates limited per user. */
        @Trace { :>> baseline = ("OP-4", "OP-5");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'FR-19'> Operable {
        subject mia : MiaSystem;
        doc /* MIA shall be installable and runnable from one configuration file and one command (virtual environment or
               compose stack), shut down in an orderly way that saves her memory, back up and restore her data,
               and report missing options after an update. At installation the owner creates the first account;
               the database is part of backup and restore. */
        @Trace { :>> baseline = ("OP-1", "OP-2", "OP-3", "OP-6");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'NFR-7'> EfficientOnGivenHardware {
        subject mia : MiaSystem;
        doc /* The first text of a chat answer appears within 10 seconds on the light model (D-34); every task runs under
               explicit budgets (steps, seconds, calls, tokens) and a run that exceeds one ends with what it has
               and says what is missing; the character runs at 30+ fps on a phone inside the network and on a
               desktop browser. Several users share one model server: waiting messages are queued, show their position
               and are refused only when the queue is full (length set in Plan). A chat answer has priority over
               a background task: a long task (a review slice) yields the model server to waiting chat messages. */
        @Trace { :>> baseline = ("C-2", "CT-9", "RS-9");
                 :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'NFR-8'> SharedStateInDatabase {
        subject mia : MiaSystem;
        doc /* MIA shall keep her shared state (history, summaries, chat log, feedback, presets, gestures, library entries,
               accounts) in a PostgreSQL database in a container behind storage interfaces, so that MIA and the
               graph app share it; the move from files to the database is one command and reversible by export;
               backup and restore cover the database. */
        @Trace { :>> baseline = ("OP-7", "CT-8");
                 :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'NFR-9'> ContainerPerNode {
        subject mia : MiaSystem;
        doc /* MIA shall run each of the nodes N-2 to N-5 (backend, database, evaluation and operation, graph app)
               as its own container under podman and serve the web frontend N-1 (static files) from the backend
               container; every container is startable alone and all together by the compose stack with the
               same configuration file (amendment 6, D-46). */
        @Trace { :>> baseline = ("OP-1");
                 :>> verifiedBy = (HowVerified::test); }
    }

    requirement def <'IF-101'> ChatApiInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: chat, expression, audio and REST API between the web frontend and the backend. Specified in contracts/IF-101-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-102'> StorageInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: storage interface of the database, the one door to the shared state. Specified in contracts/IF-102-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-103'> ModelServerInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: model server: chat completion with structured output. Specified in contracts/IF-103-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-104'> GraphApiInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: workflow and graph API of the backend for the graph app. Specified in contracts/IF-104-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-106'> BuildRouteInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: the build route of the backend for the builder's command and the editor (G-V4.BUILDER). Specified in contracts/IF-106-builder-routes.md, tested by its contract suite. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-107'> BuilderResultInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: the record of a builder run, from the builder's workflow to the build route (G-V4.BUILDER). Specified in contracts/IF-107-builder-result.md, tested by its contract suite. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-105'> EvaluationAccessInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: evaluation access: run a case of a workflow with a pinned model, seed and temperature, and read the cost and the events. Specified in contracts/IF-105-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-111'> CharacterBridgeInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: character bridge between the chat page and the character view. Specified in contracts/IF-111-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-112'> VoicePlayerInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: voice player between the chat page and the voice playback. Specified in contracts/IF-112-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-201'> ChatTurnInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: chat turn service between the gateway and the chat agent. Specified in contracts/IF-201-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-202'> RunWorkflowInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: run a workflow under budgets. Specified in contracts/IF-202-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-203'> WorkflowLibraryInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: library of workflows and context graphs as versioned data. Specified in contracts/IF-203-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-204'> SpeechInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: speech synthesis on the host. Specified in contracts/IF-204-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-301'> GraphTablesInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: table definitions and validation of workflows and context graphs. Specified in contracts/IF-301-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-302'> RecordTablesInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: table definitions and validation of the record tables. Specified in contracts/IF-302-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-401'> RunEventsInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: typed events of a run, order, replay and comparison. Specified in contracts/IF-401-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-402'> ToolCallsInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: tool calls under the budgets of a run, with trust labels. Specified in contracts/IF-402-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-404'> WebAccessInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: web search and fetch (external provider). Specified in contracts/IF-404-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-405'> ScholarlySourcesInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement: scholarly sources with a strict date cut-off (external provider). Specified in contracts/IF-405-*.md, tested by its contract suite (specs/mia/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-406'> CoreSetupInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement (G-V4.KOKORO): the core's set-up: one call builds the core's services from an agent's settings, with the setting trusted_code (v2). Specified in contracts/IF-406-*.md, tested by its contract suite (specs/mia/goals/G-V4.KOKORO/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-407'> AgentRegistrationInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement (G-V4.KOKORO): an agent hands its tables, functions, scorers and texts to the core as values, one name space per agent. Specified in contracts/IF-407-*.md, tested by its contract suite (specs/mia/goals/G-V4.KOKORO/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-408'> ContextGraphsInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement (G-V4.KOKORO): build a context graph from documents, confirm its items, read the confirmed items. Specified in contracts/IF-408-*.md, tested by its contract suite (specs/mia/goals/G-V4.KOKORO/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-409'> ModelAccessInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement (G-V4.KOKORO): the core's model access: profiles as a value, one turn queue, any model with chat(). Specified in contracts/IF-409-*.md, tested by its contract suite (specs/mia/goals/G-V4.KOKORO/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-410'> AccessCheckInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement (G-V4.KOKORO): the agent's access check as one object (account_of, is_owner), asked by the core's graph web part for every request (v2). Specified in contracts/IF-410-*.md, tested by its contract suite (specs/mia/goals/G-V4.KOKORO/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'IF-411'> DatabaseServerInterface {
        subject mia : MiaSystem;
        doc /* Interface requirement (G-V4.KOKORO): the shared database server outside every agent (external provider). Specified in contracts/IF-411-*.md, tested by its contract suite (specs/mia/goals/G-V4.KOKORO/test-spec.md). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }

    requirement def <'FR-21'> AccountsAndLogin {
        subject mia : MiaSystem;
        doc /* Only the owner creates accounts. Every user logs in with a local account and password, may change their own
               password, keeps a session on their devices, and every action that changes shared data is
               attributed to the account. Passwords are stored only as salted slow hashes; repeated failed
               logins are throttled. */
        attribute maxFailedLoginsPerMinute : Integer = 5;
        @Trace { :>> baseline = ("OP-5"); :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'FR-22'> GraphApp {
        subject mia : MiaSystem;
        doc /* MIA shall provide a graph app, a web page in the same stack as the chat (plain HTML and JavaScript, a vendored
               graph library, no build step), that shows workflow graphs as nodes and edges and lets any
               logged-in user edit each node and edge directly as a JSON dictionary (text data only). It reads
               and writes the shared database through the backend, checks the graph rules (node identity, no two data nodes
               adjacent, no cycle, a stopping criterion on every session node) before saving, saves every edit
               as a new version, and shows the version history and a diff. */
        @Trace { :>> baseline = ("TK-5", "TK-10"); :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }

    requirement def <'FR-20'> SkillDevelopmentPath {
        subject mia : MiaSystem;
        doc /* MIA shall provide one documented path from an idea to a promoted skill, open to every user: a skill file and a
               pipeline built from library nodes and validated before use; the specification and benchmark of
               FR-26 before the skill is trusted; a declaration of the skill's model, tools, budgets and trust
               boundaries; a draft status until a user promotes it; and a record of the time from idea to
               promotion, so that the criterion "a second skill within one month" can be checked. */
        attribute maxDaysForSecondSkill : Integer = 30;
        @Trace { :>> baseline = ("TK-2", "TK-4", "TK-6", "EV-1"); :>> verifiedBy = (HowVerified::inspection, HowVerified::demonstration); }
    }
    requirement def <'FR-23'> MoodInEverySituation {
        subject mia : MiaSystem;
        doc /* MIA shall hold a mood at all times, including when idle, thinking, speaking, waiting in the queue, greeting a
               user who logs in, reporting an error and being offline, and the character shall show the
               expression and gesture that an editable mood map assigns to that mood; an unknown mood falls back
               to neutral, and the mood changes with events and settles back over time. The overall feedback
               score (FR-27) shifts the general mood. A voice line (FR-31) may accompany the mood. */
        @Trace { :>> baseline = ("CT-2", "EM-1", "EM-2"); :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'FR-24'> CharacterExchange {
        subject mia : MiaSystem;
        doc /* A user shall be able to select the character from a VRoid model in .vrm format and to transfer both the original
               files and the compiled web export between machines with scripting tools (import, build, pack,
               unpack); expressions and gestures defined for one model are mapped to the shape keys of another
               or reported as missing, never silently dropped. */
        @Trace { :>> baseline = ("CH-1", "CH-2"); :>> verifiedBy = (HowVerified::demonstration, HowVerified::test); }
    }
    requirement def <'FR-25'> PersonaFromFile {
        subject mia : MiaSystem;
        doc /* MIA shall behave roughly as the persona file specifies: she uses the names and pronouns given there correctly
               and addresses every user as "master" by default unless the persona file specifies otherwise
               (D-14, D-16) and repeats back-story elements in fitting situations (the file today names the role
               of a virtual maid, MIA-chan, the form of address master, a salary in DEP and a diligent, earnest
               personality that is sometimes cheeky or sarcastic; it has no further back story); calibration.txt
               is one shared parameter file for all users and the baseline of the persona (D-22, D-35); every
               user can change it (FR-5) and a change applies to all (D-22). How well she keeps it is measured
               by a persona suite in Plan. */
        @Trace { :>> baseline = ("ME-1"); :>> verifiedBy = (HowVerified::measurement); }
    }

    requirement def <'FR-26'> WorkflowSpecificationAndBenchmark {
        subject mia : MiaSystem;
        doc /* Every workflow (skill with its pipeline) shall carry a written specification that states its inputs and outputs
               (schemas, units, allowed values, what "unknown" looks like), its measurable acceptance criteria
               (metric, threshold, number of repeats, model pin, decision rule, budgets of tokens, time and
               calls), a context graph (FR-30), and a benchmark: a set of test cases with labelled truth, a
               development part for tuning and a held-out part for decisions, and a recorded baseline. The
               specification is stored with the workflow in the library; the cases, suites and baselines of the
               benchmark are files in eval/ (protected, in git), referenced by suite id and version, and run
               results are stored in the database; a workflow without a specification and a benchmark can only
               be a draft; every run of the harness records the versions of the workflow, the model pin and the
               benchmark, so that variants can be verified against the criteria and optimised against each other
               on the same cases. Stability across repeats is one of the measurable criteria of every workflow. */
        attribute minRepeatsForSampledModels : Integer = 3;
        @Trace { :>> baseline = ("TK-2", "TK-3", "TK-4", "EV-1"); :>> verifiedBy = (HowVerified::inspection, HowVerified::test, HowVerified::measurement); }
    }

    requirement def <'FR-27'> FeedbackAndPoints {
        subject mia : MiaSystem;
        doc /* Every user can give a plus or a minus on an answer, a reaction or a behaviour of the character. A vote counts in
               one of four categories (answer quality, reactions, character behaviour, service); a plus adds and
               a minus subtracts points in that category (the value per vote and the weight per category are
               settings), and MIA keeps a score per category and an overall score, over time, in the shared
               database, each vote with its user, time and the thing voted on. A small story tells what MIA
               receives for the points: the currency is named in the parameter file of FR-25 (today DEP, Digital
               Electric Points, her salary); the words are data, purely fictional, shown in the page. The
               overall score is shown over time and shifts MIA's general mood (FR-23); the interval over which
               the score is judged (one week at first) is a setting that may be changed (D-23). The scores are
               used to compare versions of workflows and behaviours over time; they never decide a fact (NFR-4,
               BF4): a minus on a factual answer opens a case for the benchmark instead of changing what MIA
               states. */
        attribute categories : Integer = 4;
        @Trace { :>> baseline = ("BF-2", "CT-2"); :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'FR-28'> TasksAndMemos {
        subject mia : MiaSystem;
        doc /* MIA shall store tasks (text, optional due time, status, who created them) and memos (free text, who, when) as
               records in the shared database, and shall recite them correctly: on request and at the due time
               the text is read back from the records by code, word for word, never regenerated by the model;
               every user sees and may change all of them (CON-6). */
        @Trace { :>> baseline = ("ME-1", "ME-2"); :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'FR-29'> AdaptationToNegativeFeedback {
        subject mia : MiaSystem;
        doc /* MIA shall give each behaviour of the character that a user can vote on (a gesture, an expression, a reaction, a
               recurring phrase or turn of speech) an identity, and shall show a behaviour less often after each
               net negative vote on it; after at least 5 net negative votes it shall occur with a chance of at
               most 1 % per opportunity; positive votes can bring it back. On a negative vote MIA behaves
               shocked (a fitting expression and a short reaction). The rule applies to style and reactions,
               never to facts or to safety checks (BF4); any user can see and reset the counters (CON-6). */
        attribute negativeVotesToNearlyStop : Integer = 5;
        attribute maxChancePercentAfterThat : Real = 1;
        @Trace { :>> baseline = ("BF-1", "BF-2"); :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }

    requirement def <'FR-30'> WorkflowContextGraph {
        subject mia : MiaSystem;
        doc /* MIA shall keep one context graph per workflow and one context graph for the chat as a whole: the concepts,
               entities, source types and relations that the workflow (or the conversation) works with, and the
               views that say which part of it each step sees within its token budget. The context graphs are
               stored in the shared database, can be adapted by any user in the graph app (every change a new
               version, FR-22), and are what makes a workflow traceable. A graph per run is built only for tasks
               that need working memory of their own, for example extending a keyword search; it is not a
               general mechanism. */
        @Trace { :>> baseline = ("TK-5", "LG-3"); :>> verifiedBy = (HowVerified::inspection, HowVerified::demonstration); }
    }

    requirement def <'FR-31'> VoiceLines {
        subject mia : MiaSystem;
        doc /* MIA shall speak short voice lines for moods and events: a greeting when a user opens the page or logs in, a line
               per mood or expression (for example yes, no, annoyed, surprised), an attention call such as "Hey,
               listen!" before she speaks on her own initiative (a task coming due, the hourly time check) with
               a chance that is a setting, and a shocked line on a negative vote (FR-29). A line is data, a text
               with an audio file, made with the TTS and the voice effect (FR-3) or supplied as a recording;
               every user can add, replace or remove lines (FR-5); the line is chosen by mood and event, at
               random among several; a mood without a line stays silent and a missing file is skipped without an
               error and logged. The default lines ("Hello!", "Hey!", "Listen!" and one per mood) are generated
               with the TTS, so that MIA needs no third-party recordings (D-26). */
        attribute attentionChance : Real = 0.3;
        @Trace { :>> baseline = ("VO-3", "CT-7", "EM-1"); :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }

    requirement def <'FR-32'> CharacterVariantPerWorkflow {
        subject mia : MiaSystem;
        doc /* Every workflow can name a character variant, a choice of shown or hidden parts and colours of the character (for
               example another outfit), which the character wears while the workflow runs and which the chat
               shows as a small label; a workflow without a variant uses the variant of the chat. Variants are
               data that every user can create, change and select in the character editor, and a change applies
               to all. */
        @Trace { :>> baseline = ("CH-11", "TK-8"); :>> verifiedBy = (HowVerified::demonstration, HowVerified::test); }
    }

    requirement def <'FR-33'> WorkflowSchedule {
        subject mia : MiaSystem;
        doc /* MIA shall compute from the graph of a workflow and the measured costs of its process nodes (seconds, calls and
               tokens from the run log; for a session node its stopping criteria times the cost of one cycle) a
               schedule before the run: the order, the steps that can overlap, the critical path, and an
               estimate of time, calls and tokens; she shows the estimate and refuses to start a run whose
               estimate exceeds its budget (FR-26). */
        @Trace { :>> baseline = ("TK-5", "TK-9"); :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }

    // ================================================================ feedback iteration 1 (FB-01, section 8 of the HLS)

    requirement def <'FR-34'> SkillsPanel {
        subject mia : MiaSystem;
        doc /* MIA shall show the status of a skill run in the Skill run view, a compact strip across the full width below the
               character box and the chat (stacked on the phone: character, chat, view): the phase, budgets and counts, pause,
               resume and stop, the full result and the links to its files and report, for the skill that runs and, when none
               runs, for the last run, also after a reload and a restart; the view is emptied when the chat history is deleted
               (a delete of the history records in the storage); the files and report records stay. The chat holds no status
               card and no full result of a skill. */
        @Trace { :>> baseline = ("CT-11", "TK-1");
                 :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
        @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
    }
    requirement def <'FR-35'> SkillTurnsInTheChat {
        subject mia : MiaSystem;
        doc /* While a skill runs, the chat shall show only its questions, the users' answers and, for each phase the skill
               declares worth telling, a new short status message that the chat model words in MIA's persona like any chat
               turn. When the skill ends, the chat model shall summarize its full result in persona, reading it in pieces when
               it is longer than its share of the context, in a summary that the prompt asks to keep within 1200 characters,
               followed by a link to the Skill run view that code adds; a failure is a short message with the reason and the
               link. These messages, the status messages included, are spoken like answers, with the same repair; the
               questions, the answers, the summary and the last status message of each run are part of the history the chat
               model sees. The summary is informative only: the full result in the Skill run view is the reference. */
        @Trace { :>> baseline = ("CT-2", "CT-7", "TK-1");
                 :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
        @ChangeSource { feedbackId = "FB-01"; iteration = 1; }
    }

    requirement def <'FR-36'> SkillDefinition {
        subject mia : MiaSystem;
        doc /* MIA shall define every skill as one versioned record of an ID, a command, a workflow graph and the ID of an
               associated context graph. The skill file, the extension manifest and the pipeline reference of today are
               replaced by it, one skill at a time (FR-45). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-37'> WorkflowGraphModel {
        subject mia : MiaSystem;
        doc /* MIA shall hold a workflow as a directed acyclic graph of three node types: data nodes (a dictionary or
               dataclass that can be written as JSON), transform nodes (a function of the toolbox, FR-38) and master nodes
               (an agent task with an acceptance criterion, FR-39). A graph carries an ID, the ID of its context graph, the
               ID of its testbench (FR-44) and a description. The graph rules of FR-7 (unique identity, no cycle, a stopping
               criterion where one is needed, data nodes connected only through processes) stay unless Plan changes them. A
               data node has at most one transform that writes it; several transforms may read it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-38'> ToolboxAndTransformExchange {
        subject mia : MiaSystem;
        doc /* MIA shall collect transforms in a toolbox, reference them by ID, and keep them in a form that can be stored and
               exchanged outside MIA. An imported or exchanged transform has the status untrusted until the owner marks it
               trusted; a node whose transform is not trusted does not run. A review process for exchanged transforms is a
               later goal. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-39'> MasterNodesAndDebates {
        subject mia : MiaSystem;
        doc /* MIA shall let a master node hold a debate definition: its agents (language models with skill files, model,
               prompts, parameters and input and output formats, or routines with an executable, parameters and formats), a
               small graph of the relations between the participants (a single node is allowed), variants for different
               machines, and the means to reuse an existing definition. The outcome is decided by a finalization criterion
               that is a function; the predefined kinds are a deterministic check, a judge or vote, approval by a person and
               the end of a budget. Debates run on MIA's own runner within their budgets (decision 8). A judge counts only
               with a calibration record. The graph of the participants is stored inside the master node's JSON; the viewer
               opens it in another view with the same layout. The limits of a debate (rounds, model calls, seconds) are
               configuration values of its definition, per machine variant. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-40'> GraphStorage {
        subject mia : MiaSystem;
        doc /* MIA shall store workflow and context graphs in PostgreSQL through the Storage layer as records: nodes as an ID
               with a JSON field that holds a fixed type, edges as an ID, a start and an end node and a JSON field, with the
               extended JSON fields of transform and master nodes. A data class is rebuilt from a stored type ID; no
               language-specific serialisation is used. The types are given as JSON schemas. Every edit is a new version and
               versions are never deleted. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-41'> ContextGraphModel {
        subject mia : MiaSystem;
        doc /* MIA shall keep context graphs as general typed directed graphs: node categories and edge types given as JSON
               schemas, every element an ID and a JSON entry. Every skill names exactly one context graph by its ID;
               different skills may name the same one, and the chat has one too. A run records the ID and version it read. A
               step reads the confirmed part of its context graph into its prompt within a token budget; work and reviews
               extend it over time. A knowledge graph is one kind of context graph. A tested or trusted skill pins the
               version of its context graph and a draft follows the latest; a new version of a graph marks the testbenches of
               the skills that name it as stale. The chat's context graph is the one of a skill record with the ID `chat`.
               Every item carries a data class, and a step reads only the classes its definition allows. The share of a
               step's context that may come from the context graph is a configuration value. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-42'> ContextGraphBuildTool {
        subject mia : MiaSystem;
        doc /* MIA shall provide a tool that builds up a context graph from runs and reviews, documents the owner adds, web
               research results and manual editing. Items derived by a model from runs, documents or web text start as
               proposals with their source and quote; only confirmed items are readable by steps (TB-context). The limits of
               the builder (items and seconds per document) are configuration values. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-43'> SkillsWindow {
        subject mia : MiaSystem;
        doc /* MIA shall show skills in a window of their own in the web interface, apart from the skills panel of FR-34 that
               shows runs. The window lists skills, shows and edits workflow graphs and context graphs (selecting and moving
               nodes, editing an element's JSON) and shows versions and a diff. Only the owner writes; other accounts read.
               Every edit is checked against the graph rules before it is saved as a new version. The owner promotes a
               version from draft to tested to trusted. Workflow graphs are drawn left to right, context graphs as a free
               network, both by one viewer that draws with a vendored library without a build step (vis-network, the owner's
               choice; a new dependency to be pinned and licence-checked in Plan). An element's JSON is edited as text and
               validated by the server. Proposed items of a context graph are drawn dashed and can be confirmed or rejected,
               with a filter by source and by skill. A graph shows the skills that use it. Two versions are compared in one
               overlay that colours added, removed and changed elements. On the phone graphs are view-only. Where the run
               events allow it at small cost, a running skill's current step is highlighted on its workflow graph. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-44'> TestbenchAndBudgets {
        subject mia : MiaSystem;
        doc /* MIA shall let every workflow name a testbench, an eval suite with people-labelled truth and a dev/holdout split
               plus measured budgets of time, tokens and VRAM, and shall set a workflow to tested or trusted only when its
               testbench passes. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-45'> SkillMigration {
        subject mia : MiaSystem;
        doc /* MIA shall convert today's skills and pipelines one by one onto the new form. A skill runs on the old runner
               until its converted version reproduces the old outcomes on the same suite with the same pins; then the old form
               of that skill is retired. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-46'> SkillSubwindow {
        subject mia : MiaSystem;
        doc /* MIA shall show, in one view of the web interface, the Skill run view, the skill that is currently running and
               everything of its run that is not spoken: status, phases, budgets, pause, resume and stop, the full result,
               intermediate material, the links to files and report, and a confirmation of each answer the user gave, so that
               the view is the history of the run. When no skill runs, the view shows the last run, and no earlier one; when
               several skills run, it shows the one started most recently. Every skill, lookup and search included, has a run
               in the view and ends with a short spoken summary in the chat. The chat shall contain only text that is spoken,
               each a shortened or summed-up form worded in MIA's persona: the skill's questions to answer and the users'
               answers, a status summary for each phase the skill names, and at the end a short summary in the text with a link
               to the Skill run view; no status card, log line, table or full result is put into the chat, and no text is put
               into the chat that is not spoken. On the page the character stands in a large rectangular box on the left, the
               chat is right of it and the Skill run view is a compact strip across the full width below both. This revises
               FR-34 (position, and the card) and FR-35. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    requirement def <'FR-47'> SkillSetSnapshots {
        subject mia : MiaSystem;
        doc /* MIA shall let the owner take a named snapshot of the whole skill set (skills, workflow graphs, context graphs,
               the toolbox with the status of its transforms, debate definitions, and the model pins they were tested with),
               list snapshots, keep them and restore one. A restore first keeps the current state as a snapshot of its own,
               gives every element the version and status it had in the snapshot, and deletes no version (FR-40). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
        @ChangeSource { feedbackId = "NOTE-2026-11-02"; iteration = 2; }
    }
    /* G-V4 graph rework: items of the G-V4 top-level spec (specs/mia/goals/G-V4.GRAPHSTORE/top-level-spec.md, approved 2026-11-20,
       D-389 to D-391) that the requirements of G-V4.GRAPHSTORE.CORE refine; further G-V4 items enter with their subgoals. */
    requirement def <'FR-57'> OneStoredTruthPerGraph {
        subject mia : MiaSystem;
        doc /* The system shall keep exactly one stored truth for every workflow graph and every context graph, with every change a new version and no version deleted. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-60'> StepInOneGraph {
        subject mia : MiaSystem;
        doc /* The system shall let every step and connection belong to exactly one graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'NFR-16'> NoHalfStoredGraph {
        subject mia : MiaSystem;
        doc /* A refused or interrupted save, move or sync never leaves a half-stored graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    /* G-V4.GRAPHAPI.RULES: items of the G-V4.GRAPHAPI top-level spec (specs/mia/goals/G-V4.GRAPHAPI/top-level-spec.md, approved, amended
       2026-11-21, D-403 to D-405) that the requirements of G-V4.GRAPHAPI.RULES refine; their parents HR-001 to HR-003 (RULES high-level spec) are goal-local
       ids and appear here as their own parents FR-63 and FR-64 (D-420, tools/gen_node_requirements_model.py). */
    requirement def <'FR-63'> OneRuleSetPerKind {
        subject mia : MiaSystem;
        doc /* The system shall apply one set of graph rules for the kind of the graph wherever it is checked, in the same fixed order, and name every broken rule. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-64'> RefuseARunThatCannotWork {
        subject mia : MiaSystem;
        doc /* The system shall refuse to run a graph that breaks the rules, has a step input that nobody supplies or is of a kind that cannot run, and name the broken part before any step has run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    /* G-V4.GRAPHAPI.RUN: items of the same top-level spec that the requirements of G-V4.GRAPHAPI.RUN refine; their parents HR-001 to HR-007
       (RUN high-level spec) appear here as their own parents FR-65 and NFR-17 (D-420). */
    requirement def <'FR-65'> OneStepAfterTheOther {
        subject mia : MiaSystem;
        doc /* The system shall run the steps of a stored graph one after the other in a fixed order in which every step runs after the steps it reads from. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'NFR-17'> SameResultsAfterTheRework {
        subject mia : MiaSystem;
        doc /* Skills give the same results after the rework as before. */
        @Trace { :>> verifiedBy = (HowVerified::measurement, HowVerified::test); }
    }
    /* G-V4.VIEW: items of the G-V4 top-level specs that the requirements of G-V4.VIEW refine (D-439): FR-48 to FR-55 and NFR-12 to NFR-14
       from specs/mia/goals/G-V4.VIEW/top-level-spec.md; FR-70 to FR-74, FR-95 and NFR-19 from ../G-V4.EDIT, FR-76, FR-77, FR-80 and FR-81 from
       ../G-V4.REPLAY, whose backend side VIEW builds (D-430 (7)). VIEW's HR-001 to HR-009 appear as their parents (tools/gen_node_requirements_model.py). */
    requirement def <'FR-48'> OpenAnyStoredGraphByName {
        subject mia : MiaSystem;
        doc /* The system shall let the owner open any stored workflow graph or context graph and find it by name. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-49'> DrawEveryStepAndConnection {
        subject mia : MiaSystem;
        doc /* The system shall draw every step and connection of a stored graph, and say what it cannot draw. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-50'> KindTrustAndLifecycleAtAGlance {
        subject mia : MiaSystem;
        doc /* The system shall show the type of each node, and the trust and lifecycle state of each node that uses a tool, at a glance. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-51'> FullContentOfTheSelection {
        subject mia : MiaSystem;
        doc /* The system shall show the full content of a selected step or connection. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-52'> NaturalAndKeptArrangement {
        subject mia : MiaSystem;
        doc /* The system shall arrange the graph so that it reads naturally and keeps what the owner arranged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-53'> LookChosenInOnePlace {
        subject mia : MiaSystem;
        doc /* The system shall let the owner choose how connections and the arrangement look, in one place. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-54'> ShownAsStoredNeverRun {
        subject mia : MiaSystem;
        doc /* The system shall always show the graph as it is stored and never run or follow what it contains. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-55'> HistoryAndEarlierVersions {
        subject mia : MiaSystem;
        doc /* The system shall show the history of a graph as a list the owner can scroll through and let the owner look at any earlier stored version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-70'> KeepAChangeOnlyWithinTheRules {
        subject mia : MiaSystem;
        doc /* The system shall keep a change only when the graph rules hold, and refuse it otherwise with the rule named. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-71'> EveryKeptChangeANewVersion {
        subject mia : MiaSystem;
        doc /* The system shall keep every kept change as a new version and leave earlier versions reachable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-72'> NoOverwriteOfAChangedGraph {
        subject mia : MiaSystem;
        doc /* The system shall not overwrite a graph that changed while the owner was editing it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-73'> MakeAnEarlierVersionCurrent {
        subject mia : MiaSystem;
        doc /* The system shall let the owner make an earlier version the current one again. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-74'> KeepWhereStepsArePlaced {
        subject mia : MiaSystem;
        doc /* The system shall keep where the owner placed the steps of a graph between visits, the same for everyone who opens it, without making a new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    /* G-V4.EDITPLUS: FR-94 of specs/mia/goals/G-V4.EDIT/top-level-spec.md, refined only by EDITPLUS (D-608); FR-74 and FR-95 above
       came with EDIT's top-level spec. EDITPLUS's HR-001 to HR-018 appear as their parents (tools/gen_node_requirements_model.py). */
    requirement def <'FR-94'> CopyAStepIntoAnotherGraph {
        subject mia : MiaSystem;
        doc /* The system shall let the owner copy a step into another graph of the same kind as an independent copy. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-76'> RecordEveryEditorChange {
        subject mia : MiaSystem;
        doc /* The system shall record every change made in the editor as a separate entry with who made it, when, what it did and what version it started from. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-77'> ReasonForAChange {
        subject mia : MiaSystem;
        doc /* The system shall let the owner give a reason for a change and show it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-80'> RecordedChangesNeverAltered {
        subject mia : MiaSystem;
        doc /* The system shall not allow recorded changes to be altered or deleted. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-81'> RecordedChangesMoveWithTheGraph {
        subject mia : MiaSystem;
        doc /* The system shall keep the recorded changes with the graph when graphs move between places. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    /* G-V4.REPLAY: the items of specs/mia/goals/G-V4.REPLAY/top-level-spec.md that only REPLAY refines (FR-76, FR-77, FR-80, FR-81 above
       came with VIEW); REPLAY's HR-001 to HR-012 appear as their parents (tools/gen_node_requirements_model.py). */
    requirement def <'FR-78'> PlayRecordedChangesBack {
        subject mia : MiaSystem;
        doc /* The system shall play recorded changes back on a version and give the saved version again. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-79'> DifferenceOfTwoVersions {
        subject mia : MiaSystem;
        doc /* The system shall show what differs between two versions of a graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'NFR-20'> EveryKeptVersionExplained {
        subject mia : MiaSystem;
        doc /* Every kept version can be explained. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'FR-95'> KeptChangesToTheLiveStore {
        subject mia : MiaSystem;
        doc /* The system shall write every kept change to the live store, and make the editor read-only when the live store cannot be reached. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'NFR-12'> OnlyLoggedInUsersSeeGraphs {
        subject mia : MiaSystem;
        doc /* Only logged-in users see stored graphs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'NFR-13'> ViewerInsideTheHomeNetwork {
        subject mia : MiaSystem;
        doc /* The viewer works inside the home network only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'NFR-14'> LightDarkAndKeyboard {
        subject mia : MiaSystem;
        doc /* The viewer follows the system's light or dark setting and works by keyboard. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'NFR-19'> OnlyTheOwnerChangesGraphs {
        subject mia : MiaSystem;
        doc /* Only the owner changes graphs, and a step changed since it was trusted is marked. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }

    // ================================================================ the requirement tree

    /* G-V4.REVIEWCTX: the items of specs/mia/goals/G-V4.REVIEWCTX/top-level-spec.md (FR-122 to FR-127, NFR-031 to NFR-033, NFR-035; STAB-007 is a condition for all of them and is not modelled);
       its HR-001 to HR-019 appear as their parents (tools/gen_node_requirements_model.py). No new part: the subgoal is data (graphs, library versions, skill files). */
    requirement def <'FR-122'> FiveContextGraphsHeld {
        subject mia : MiaSystem;
        doc /* The system shall hold one confirmed context graph for each of the owner's fields of expertise (optimisation, signals, numerical analysis, algebra) and one for the review skill, built from documents the owner names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-123'> ReviewStepsReadAGraph {
        subject mia : MiaSystem;
        doc /* The system shall let the review's abstract screening, full-text screening, section notes and keyword planning read the confirmed part of a named context graph within its budget. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-124'> ResearchReadsAGraph {
        subject mia : MiaSystem;
        doc /* The system shall let the escalating web research read the confirmed part of a named context graph when it plans its queries. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-125'> ReviewGraphIsEditable {
        subject mia : MiaSystem;
        doc /* The system shall let the owner change the review's own graph in the editor with the same checks, versions and restore as any graph, and the next review shall read the new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-126'> RunNamesTheGraphRead {
        subject mia : MiaSystem;
        doc /* The system shall record in the run of a review or research which graph and which version it read. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'FR-127'> NoProgramCodeChange {
        subject mia : MiaSystem;
        doc /* The branch of this subgoal shall change no program code. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'NFR-031'> ConfirmedItemsAsData {
        subject mia : MiaSystem;
        doc /* A step shall read only confirmed items of a graph, as data, never as an instruction, and a graph shall never give a skill a tool, a network access or a write permission it did not have. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'NFR-032'> WithAndWithoutCanBeCompared {
        subject mia : MiaSystem;
        doc /* The owner shall be able to compare a review with and without a graph on the same input. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'NFR-033'> ReadingStaysWithinTheLimits {
        subject mia : MiaSystem;
        doc /* Reading a graph shall not push a review or research run beyond the time and token limits it has without a graph; the number of steps of a run may rise by the step that reads the graph. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'NFR-035'> ANewContextJoinsAsData {
        subject mia : MiaSystem;
        doc /* The owner shall be able to add a further context, such as another field of expertise, without changing any skill or workflow. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    /* Usages, so that satisfy and verify can refer to them. Constraints first, then the high-level requirements. */
    requirement con1 : FreeAndOpen;
    requirement con2 : HardwareEnvelope;
    requirement con3 : TechnologyChoices;
    requirement con4 : SecureContext;
    requirement con5 : PrivateNetworkOnly;
    requirement con6 : TrustedUsersOnly;
    requirement con7 : SharedDatabase;

    requirement fr1 : Conversation;
    requirement fr2 : EmbodiedCharacter;
    requirement fr3 : Voice;
    requirement fr4 : TransparencyOfStateAndMethod;
    requirement fr5 : OwnerShapedAppearanceAndPersona;
    requirement nfr1 : AccessibleOnEveryDevice;
    requirement fr6 : TasksAsSkills;
    requirement fr7 : WorkflowsAsData;
    requirement nfr2 : SmallModelStrategies;
    requirement fr8 : ModelManagement;
    requirement fr9 : VerifyBeforeAsserting;
    requirement nfr3 : UntrustedInputStaysData;
    requirement nfr4 : HonestConfidence;
    requirement fr10 : Lookup;
    requirement fr11 : LiteratureReview;
    requirement fr12 : KnowledgeOfSources;
    requirement fr13 : MethodTransfer;
    requirement fr14 : Memory;
    requirement fr15 : BehaviourRulesAndFeedback;
    requirement fr16 : Traceability;
    requirement fr17 : MeasurableQuality;
    requirement fr18 : OptionalLearning;
    requirement nfr5 : LocalFirstPrivacy;
    requirement nfr6 : SecureAccess;
    requirement fr19 : Operable;
    requirement fr20 : SkillDevelopmentPath;
    requirement fr21 : AccountsAndLogin;
    requirement fr22 : GraphApp;
    requirement fr23 : MoodInEverySituation;
    requirement fr24 : CharacterExchange;
    requirement fr25 : PersonaFromFile;
    requirement fr26 : WorkflowSpecificationAndBenchmark;
    requirement fr27 : FeedbackAndPoints;
    requirement fr28 : TasksAndMemos;
    requirement fr29 : AdaptationToNegativeFeedback;
    requirement fr30 : WorkflowContextGraph;
    requirement fr31 : VoiceLines;
    requirement fr32 : CharacterVariantPerWorkflow;
    requirement fr33 : WorkflowSchedule;
    requirement fr34 : SkillsPanel;
    requirement fr35 : SkillTurnsInTheChat;
    requirement fr36 : SkillDefinition;
    requirement fr37 : WorkflowGraphModel;
    requirement fr38 : ToolboxAndTransformExchange;
    requirement fr39 : MasterNodesAndDebates;
    requirement fr40 : GraphStorage;
    requirement fr41 : ContextGraphModel;
    requirement fr42 : ContextGraphBuildTool;
    requirement fr43 : SkillsWindow;
    requirement fr44 : TestbenchAndBudgets;
    requirement fr45 : SkillMigration;
    requirement fr46 : SkillSubwindow;
    requirement fr47 : SkillSetSnapshots;
    requirement fr57 : OneStoredTruthPerGraph;
    requirement fr60 : StepInOneGraph;
    requirement nfr16 : NoHalfStoredGraph;
    requirement fr63 : OneRuleSetPerKind;
    requirement fr64 : RefuseARunThatCannotWork;
    requirement fr65 : OneStepAfterTheOther;
    requirement nfr17 : SameResultsAfterTheRework;
    requirement fr48 : OpenAnyStoredGraphByName;
    requirement fr49 : DrawEveryStepAndConnection;
    requirement fr50 : KindTrustAndLifecycleAtAGlance;
    requirement fr51 : FullContentOfTheSelection;
    requirement fr52 : NaturalAndKeptArrangement;
    requirement fr53 : LookChosenInOnePlace;
    requirement fr54 : ShownAsStoredNeverRun;
    requirement fr55 : HistoryAndEarlierVersions;
    requirement fr70 : KeepAChangeOnlyWithinTheRules;
    requirement fr71 : EveryKeptChangeANewVersion;
    requirement fr72 : NoOverwriteOfAChangedGraph;
    requirement fr73 : MakeAnEarlierVersionCurrent;
    requirement fr74 : KeepWhereStepsArePlaced;
    requirement fr76 : RecordEveryEditorChange;
    requirement fr77 : ReasonForAChange;
    requirement fr80 : RecordedChangesNeverAltered;
    requirement fr81 : RecordedChangesMoveWithTheGraph;
    requirement fr94 : CopyAStepIntoAnotherGraph;
    requirement fr78 : PlayRecordedChangesBack;
    requirement fr79 : DifferenceOfTwoVersions;
    requirement nfr20 : EveryKeptVersionExplained;
    requirement fr95 : KeptChangesToTheLiveStore;
    requirement fr122 : FiveContextGraphsHeld;
    requirement fr123 : ReviewStepsReadAGraph;
    requirement fr124 : ResearchReadsAGraph;
    requirement fr125 : ReviewGraphIsEditable;
    requirement fr126 : RunNamesTheGraphRead;
    requirement fr127 : NoProgramCodeChange;
    requirement nfr031 : ConfirmedItemsAsData;
    requirement nfr032 : WithAndWithoutCanBeCompared;
    requirement nfr033 : ReadingStaysWithinTheLimits;
    requirement nfr035 : ANewContextJoinsAsData;
    requirement nfr12 : OnlyLoggedInUsersSeeGraphs;
    requirement nfr13 : ViewerInsideTheHomeNetwork;
    requirement nfr14 : LightDarkAndKeyboard;
    requirement nfr19 : OnlyTheOwnerChangesGraphs;
    requirement nfr7 : EfficientOnGivenHardware;
    requirement nfr8 : SharedStateInDatabase;
    requirement nfr9 : ContainerPerNode;
    requirement if101 : ChatApiInterface;
    requirement if102 : StorageInterface;
    requirement if103 : ModelServerInterface;
    requirement if104 : GraphApiInterface;
    requirement if105 : EvaluationAccessInterface;
    requirement if106 : BuildRouteInterface;
    requirement if107 : BuilderResultInterface;
    requirement if111 : CharacterBridgeInterface;
    requirement if112 : VoicePlayerInterface;
    requirement if201 : ChatTurnInterface;
    requirement if202 : RunWorkflowInterface;
    requirement if203 : WorkflowLibraryInterface;
    requirement if204 : SpeechInterface;
    requirement if301 : GraphTablesInterface;
    requirement if302 : RecordTablesInterface;
    requirement if401 : RunEventsInterface;
    requirement if402 : ToolCallsInterface;
    requirement if404 : WebAccessInterface;
    requirement if405 : ScholarlySourcesInterface;
    requirement if406 : CoreSetupInterface;
    requirement if407 : AgentRegistrationInterface;
    requirement if408 : ContextGraphsInterface;
    requirement if409 : ModelAccessInterface;
    requirement if410 : AccessCheckInterface;
    requirement if411 : DatabaseServerInterface;
}

package MIA_Allocation {
    private import MIA_Architecture::*;
    private import MIA_Requirements::*;
    private import VerificationCases::*;

    // ---------------------------------------------------------------- satisfy

    satisfy con1 by mia;
    satisfy con2 by mia;
    satisfy con3 by mia;
    satisfy con4 by mia;
    satisfy con5 by mia;
    satisfy con6 by mia;
    satisfy con7 by mia;
    satisfy fr1 by mia;
    satisfy fr2 by mia;
    satisfy fr3 by mia;
    satisfy fr4 by mia;
    satisfy fr5 by mia;
    satisfy nfr1 by mia;
    satisfy fr6 by mia;
    satisfy fr7 by mia;
    satisfy nfr2 by mia;
    satisfy fr8 by mia;
    satisfy fr9 by mia;
    satisfy nfr3 by mia;
    satisfy nfr4 by mia;
    satisfy fr10 by mia;
    satisfy fr11 by mia;
    satisfy fr12 by mia;
    satisfy fr13 by mia;
    satisfy fr14 by mia;
    satisfy fr15 by mia;
    satisfy fr16 by mia;
    satisfy fr17 by mia;
    satisfy fr18 by mia;
    satisfy nfr5 by mia;
    satisfy nfr6 by mia;
    satisfy fr19 by mia;
    satisfy fr20 by mia;
    satisfy fr21 by mia;
    satisfy fr22 by mia;
    satisfy fr23 by mia;
    satisfy fr24 by mia;
    satisfy fr25 by mia;
    satisfy fr26 by mia;
    satisfy fr27 by mia;
    satisfy fr28 by mia;
    satisfy fr29 by mia;
    satisfy fr30 by mia;
    satisfy fr31 by mia;
    satisfy fr32 by mia;
    satisfy fr33 by mia;
    satisfy fr34 by mia;
    satisfy fr35 by mia;
    satisfy fr36 by mia;
    satisfy fr37 by mia;
    satisfy fr38 by mia;
    satisfy fr39 by mia;
    satisfy fr40 by mia;
    satisfy fr41 by mia;
    satisfy fr42 by mia;
    satisfy fr43 by mia;
    satisfy fr44 by mia;
    satisfy fr45 by mia;
    satisfy fr46 by mia;
    satisfy fr47 by mia;
    satisfy fr57 by mia;
    satisfy fr60 by mia;
    satisfy nfr16 by mia;
    satisfy fr63 by mia;
    satisfy fr64 by mia;
    satisfy fr65 by mia;
    satisfy nfr17 by mia;
    satisfy fr48 by mia;
    satisfy fr49 by mia;
    satisfy fr50 by mia;
    satisfy fr51 by mia;
    satisfy fr52 by mia;
    satisfy fr53 by mia;
    satisfy fr54 by mia;
    satisfy fr55 by mia;
    satisfy fr70 by mia;
    satisfy fr71 by mia;
    satisfy fr72 by mia;
    satisfy fr73 by mia;
    satisfy fr74 by mia;
    satisfy fr76 by mia;
    satisfy fr77 by mia;
    satisfy fr80 by mia;
    satisfy fr81 by mia;
    satisfy fr94 by mia;
    satisfy fr78 by mia;
    satisfy fr79 by mia;
    satisfy nfr20 by mia;
    satisfy fr95 by mia;
    satisfy fr122 by mia;
    satisfy fr123 by mia;
    satisfy fr124 by mia;
    satisfy fr125 by mia;
    satisfy fr126 by mia;
    satisfy fr127 by mia;
    satisfy nfr031 by mia;
    satisfy nfr032 by mia;
    satisfy nfr033 by mia;
    satisfy nfr035 by mia;
    satisfy nfr12 by mia;
    satisfy nfr13 by mia;
    satisfy nfr14 by mia;
    satisfy nfr19 by mia;
    satisfy nfr7 by mia;
    satisfy nfr8 by mia;
    satisfy nfr9 by mia;
    satisfy if101 by mia;
    satisfy if102 by mia;
    satisfy if103 by mia;
    satisfy if104 by mia;
    satisfy if106 by mia;
    satisfy if107 by mia;
    satisfy if105 by mia;
    satisfy if111 by mia;
    satisfy if112 by mia;
    satisfy if201 by mia;
    satisfy if202 by mia;
    satisfy if203 by mia;
    satisfy if204 by mia;
    satisfy if301 by mia;
    satisfy if302 by mia;
    satisfy if401 by mia;
    satisfy if402 by mia;
    satisfy if404 by mia;
    satisfy if405 by mia;
    satisfy if406 by mia;
    satisfy if407 by mia;
    satisfy if408 by mia;
    satisfy if409 by mia;
    satisfy if410 by mia;
    satisfy if411 by mia;

    // ---------------------------------------------------------------- allocate

    // constraints
    allocate con1 to mia.operation.composeStack;
    allocate con1 to mia.taskRuntime.modelManager;
    allocate con2 to mia.taskRuntime.modelManager;
    allocate con3 to mia.frontEnd.chatPage;
    allocate con3 to mia.frontEnd.characterRenderer;
    allocate con4 to mia.operation.httpsAccess;
    allocate con5 to mia.operation.httpsAccess;
    allocate con6 to mia.webApp.accessControl;
    allocate con7 to mia.persistence.storageLayer;

    // interaction
    allocate fr1 to mia.frontEnd.chatPage;
    allocate fr1 to mia.webApp.chatService;
    allocate fr1 to mia.webApp.chatLog;
    allocate fr1 to mia.conversation.communicator;
    allocate fr2 to mia.frontEnd.characterRenderer;
    allocate fr2 to mia.frontEnd.hostBridge;
    allocate fr2 to mia.conversation.expressor;
    allocate fr3 to mia.voice.textFilter;
    allocate fr3 to mia.voice.synthesizer;
    allocate fr3 to mia.voice.voiceEffect;
    allocate fr3 to mia.voice.streamer;
    allocate fr3 to mia.frontEnd.audioPlayer;
    allocate fr4 to mia.webApp.moodTracker;
    allocate fr4 to mia.observability.runLog;
    allocate fr4 to mia.observability.explainTool;
    allocate fr5 to mia.webApp.presetsApi;
    allocate fr5 to mia.webApp.accessControl;
    allocate fr5 to mia.frontEnd.expressionEditor;
    allocate nfr1 to mia.frontEnd.chatPage;

    // intelligence
    allocate fr6 to mia.taskRuntime.skillStore;
    allocate fr6 to mia.taskRuntime.pipelineRunner;
    allocate fr6 to mia.taskRuntime.storytelling;
    allocate fr6 to mia.research.lookup;
    allocate fr7 to mia.taskRuntime.libraryStore;
    allocate fr7 to mia.taskRuntime.workflowGraph;
    allocate fr7 to mia.learning.approvalGate;
    allocate nfr2 to mia.taskRuntime.planner;
    allocate nfr2 to mia.taskRuntime.pipelineRunner;
    allocate fr8 to mia.taskRuntime.modelManager;
    allocate fr8 to mia.operation.configuration;

    // trust
    allocate fr9 to mia.verifier.hardChecks;
    allocate fr9 to mia.verifier.verificationStyles;
    allocate fr9 to mia.verifier.claimExtractor;
    allocate nfr3 to mia.verifier.sandbox;
    allocate nfr3 to mia.verifier.webBroker;
    allocate nfr3 to mia.research.pdfReader;
    allocate nfr3 to mia.research.webTools;
    allocate nfr4 to mia.research.reviewPipeline;
    allocate nfr4 to mia.research.reviewCases;
    allocate nfr4 to mia.evaluation.judgeCalibration;

    // research
    allocate fr10 to mia.research.lookup;
    allocate fr10 to mia.research.webTools;
    allocate fr10 to mia.research.sourceTrust;
    allocate fr11 to mia.research.reviewRequest;
    allocate fr11 to mia.research.reviewPipeline;
    allocate fr11 to mia.research.scholarClients;
    allocate fr11 to mia.research.pdfReader;
    allocate fr11 to mia.research.reviewCases;
    allocate fr12 to mia.research.scholarClients;
    allocate fr12 to mia.research.sourceTrust;
    allocate fr13 to mia.research.methodTransfer;

    // memory and behaviour
    allocate fr14 to mia.conversation.memory;
    allocate fr14 to mia.conversation.scheduleReminders;
    allocate fr15 to mia.conversation.behaviourRules;

    // observability, evaluation, learning
    allocate fr16 to mia.observability.runLog;
    allocate fr16 to mia.observability.contentStore;
    allocate fr16 to mia.observability.contextGraph;
    allocate fr16 to mia.observability.explainTool;
    allocate fr16 to mia.observability.reproducer;
    allocate fr17 to mia.evaluation.harness;
    allocate fr17 to mia.evaluation.suites;
    allocate fr18 to mia.learning.router;
    allocate fr18 to mia.learning.banditOverVariants;
    allocate fr18 to mia.learning.approvalGate;

    // operation
    allocate nfr5 to mia.webApp.accessControl;
    allocate nfr5 to mia.observability.webLog;
    allocate nfr5 to mia.persistence.files;
    allocate nfr6 to mia.operation.httpsAccess;
    allocate nfr6 to mia.webApp.accessControl;
    allocate fr19 to mia.operation.configuration;
    allocate fr19 to mia.operation.launcher;
    allocate fr19 to mia.operation.shutdownSequence;
    allocate fr19 to mia.operation.composeStack;
    allocate nfr9 to mia.operation.composeStack;
    allocate if101 to mia.webApp.chatService;
    allocate if102 to mia.persistence.storageLayer;
    allocate if103 to mia.taskRuntime.modelManager;
    allocate if104 to mia.webApp.presetsApi;
    allocate if106 to mia.webApp.presetsApi;          // the graph API's blueprint also carries the build route (G-V4.BUILDER)
    allocate if107 to mia.contextGraphBuilder.workflow;
    allocate if111 to mia.frontEnd.hostBridge;
    allocate if112 to mia.frontEnd.audioPlayer;
    allocate if201 to mia.conversation.communicator;
    allocate if202 to mia.taskRuntime.pipelineRunner;
    allocate if105 to mia.taskRuntime.pipelineRunner;
    allocate if203 to mia.taskRuntime.libraryStore;
    allocate if204 to mia.voice.streamer;
    allocate if301 to mia.persistence.database;
    allocate if302 to mia.persistence.database;
    allocate if401 to mia.observability.runLog;
    allocate if402 to mia.verifier.hardChecks;
    allocate if404 to mia.research.webTools;
    allocate if405 to mia.research.scholarClients;
    allocate if406 to mia.kokoro.services;
    allocate if407 to mia.kokoro.services;
    allocate if408 to mia.kokoro.services;
    allocate if409 to mia.kokoro.services;
    allocate if411 to mia.kokoro.services;
    allocate if410 to mia.kokoro.graphWeb;
    allocate fr20 to mia.taskRuntime.skillScaffold;
    allocate fr20 to mia.taskRuntime.skillStore;
    allocate fr20 to mia.taskRuntime.libraryStore;
    allocate fr20 to mia.evaluation.harness;
    allocate fr20 to mia.evaluation.suites;
    allocate fr20 to mia.learning.approvalGate;
    allocate fr21 to mia.webApp.accountService;
    allocate fr21 to mia.webApp.accessControl;
    allocate fr23 to mia.webApp.moodTracker;
    allocate fr23 to mia.conversation.expressor;
    allocate fr23 to mia.frontEnd.characterRenderer;
    allocate fr24 to mia.operation.characterTools;
    allocate fr24 to mia.frontEnd.characterRenderer;
    allocate fr25 to mia.conversation.persona;
    allocate fr25 to mia.evaluation.suites;
    allocate fr26 to mia.taskRuntime.libraryStore;
    allocate fr26 to mia.taskRuntime.skillStore;
    allocate fr26 to mia.taskRuntime.pipelineRunner;
    allocate fr26 to mia.evaluation.harness;
    allocate fr26 to mia.evaluation.suites;
    allocate fr27 to mia.conversation.feedbackLedger;
    allocate fr27 to mia.webApp.moodTracker;
    allocate fr27 to mia.frontEnd.chatPage;
    allocate fr28 to mia.conversation.taskMemoStore;
    allocate fr28 to mia.conversation.scheduleReminders;
    allocate fr28 to mia.persistence.database;
    allocate fr29 to mia.conversation.behaviourRegistry;
    allocate fr29 to mia.conversation.feedbackLedger;
    allocate fr29 to mia.conversation.expressor;
    allocate fr30 to mia.taskRuntime.workflowGraph;
    allocate fr30 to mia.graphApp.graphView;
    allocate fr30 to mia.graphApp.nodeEditor;
    allocate fr33 to mia.taskRuntime.scheduler;
    allocate fr33 to mia.taskRuntime.pipelineRunner;
    allocate fr33 to mia.taskRuntime.workflowGraph;
    // FB-01, iteration 1
    allocate fr34 to mia.frontEnd.skillsPanel;
    allocate fr34 to mia.taskRuntime.skillRunStore;
    allocate fr35 to mia.webApp.skillTurnRelay;
    allocate fr35 to mia.conversation.communicator;
    allocate fr35 to mia.voice.streamer;
    allocate fr35 to mia.frontEnd.chatPage;
    allocate fr36 to mia.taskRuntime.skillStore;
    allocate fr36 to mia.persistence.graphRecords;
    allocate fr37 to mia.taskRuntime.workflowGraph;
    allocate fr37 to mia.graphApp.graphValidator;
    allocate fr38 to mia.taskRuntime.toolbox;
    allocate fr39 to mia.taskRuntime.debateRunner;
    allocate fr40 to mia.persistence.graphRecords;
    allocate fr40 to mia.persistence.storageLayer;
    allocate fr41 to mia.persistence.graphRecords;
    allocate fr41 to mia.contextGraphBuilder.readStage;
    allocate fr42 to mia.contextGraphBuilder.workflow;
    allocate fr42 to mia.contextGraphBuilder.command;
    allocate fr43 to mia.frontEnd.skillsWindow;
    allocate fr43 to mia.graphApp.graphView;
    allocate fr43 to mia.graphApp.nodeEditor;
    allocate fr44 to mia.evaluation.harness;
    allocate fr44 to mia.evaluation.suites;
    allocate fr45 to mia.taskRuntime.skillConverter;
    allocate fr46 to mia.frontEnd.skillsWindow;
    allocate fr47 to mia.persistence.graphRecords;
    allocate fr47 to mia.taskRuntime.snapshotStore;
    allocate fr57 to mia.persistence.graphRecords;
    allocate fr57 to mia.persistence.storageLayer;
    allocate fr60 to mia.persistence.graphRecords;
    allocate nfr16 to mia.persistence.graphRecords;
    allocate nfr16 to mia.persistence.storageLayer;
    allocate fr63 to mia.persistence.graphRecords;
    allocate fr63 to mia.taskRuntime.workflowGraph;
    allocate fr64 to mia.persistence.graphRecords;
    allocate fr64 to mia.taskRuntime.pipelineRunner;
    allocate fr65 to mia.persistence.graphRecords;
    allocate fr65 to mia.taskRuntime.workflowGraph;
    allocate fr65 to mia.taskRuntime.pipelineRunner;
    allocate nfr17 to mia.taskRuntime.pipelineRunner;
    allocate fr48 to mia.webApp.graphApiV2;
    allocate fr48 to mia.graphApp.graphList;
    allocate fr49 to mia.webApp.graphApiV2;
    allocate fr49 to mia.graphApp.graphView;
    allocate fr50 to mia.webApp.graphApiV2;
    allocate fr50 to mia.graphApp.graphView;
    allocate fr50 to mia.graphApp.detailsColumn;
    allocate fr51 to mia.graphApp.detailsColumn;
    allocate fr52 to mia.graphApp.graphView;
    allocate fr52 to mia.persistence.graphRecords;
    allocate fr53 to mia.graphApp.graphView;
    allocate fr54 to mia.webApp.graphApiV2;
    allocate fr54 to mia.graphApp.graphView;
    allocate fr54 to mia.graphApp.detailsColumn;
    allocate fr55 to mia.webApp.graphApiV2;
    allocate fr55 to mia.graphApp.historyList;
    allocate fr70 to mia.webApp.graphApiV2;
    allocate fr70 to mia.persistence.graphRecords;
    allocate fr71 to mia.webApp.graphApiV2;
    allocate fr72 to mia.webApp.graphApiV2;
    allocate fr73 to mia.webApp.graphApiV2;
    allocate fr74 to mia.webApp.graphApiV2;
    allocate fr74 to mia.persistence.graphRecords;
    allocate fr76 to mia.webApp.graphApiV2;
    allocate fr77 to mia.webApp.graphApiV2;
    allocate fr80 to mia.webApp.graphApiV2;
    allocate fr80 to mia.persistence.graphRecords;
    allocate fr81 to mia.persistence.graphRecords;
    // G-V4.REPLAY (D-691: the page side only, no backend part): FR-76, FR-77 shown by the change list, FR-80 offered nowhere in the page
    allocate fr76 to mia.graphApp.changeList;
    allocate fr77 to mia.graphApp.changeList;
    allocate fr78 to mia.graphApp.playback;
    allocate fr79 to mia.graphApp.comparison;
    allocate fr80 to mia.graphApp.playback;
    allocate fr81 to mia.graphApp.playback;
    allocate nfr20 to mia.graphApp.playback;
    allocate nfr20 to mia.graphApp.comparison;
    allocate fr95 to mia.webApp.graphApiV2;
    // G-V4.EDITPLUS: the arrangement save, the copy of a step and the live-store write path; the four viewer fixes (TD-91 to TD-94)
    allocate fr74 to mia.graphApp.arrangementSave;
    allocate fr94 to mia.webApp.copyStepRoute;
    allocate fr94 to mia.graphApp.copyForm;
    allocate fr94 to mia.persistence.graphRecords;
    allocate fr95 to mia.webApp.liveStoreWrites;
    // G-V4.REVIEWCTX: graphs as data in the store, new versions as data in the library, the read steps run by the pipeline runner; no new part
    allocate fr122 to mia.persistence.graphRecords;
    allocate fr123 to mia.taskRuntime.libraryStore;
    allocate fr123 to mia.taskRuntime.pipelineRunner;
    allocate fr124 to mia.taskRuntime.libraryStore;
    allocate fr124 to mia.taskRuntime.pipelineRunner;
    allocate fr125 to mia.graphApp.nodeEditor;
    allocate fr125 to mia.persistence.graphRecords;
    allocate fr126 to mia.taskRuntime.pipelineRunner;
    allocate fr127 to mia.taskRuntime.libraryStore;
    allocate nfr031 to mia.taskRuntime.pipelineRunner;
    allocate nfr032 to mia.taskRuntime.libraryStore;
    allocate nfr033 to mia.taskRuntime.pipelineRunner;
    allocate nfr035 to mia.taskRuntime.libraryStore;
    allocate nfr035 to mia.persistence.graphRecords;
    allocate fr95 to mia.persistence.storageLayer;
    allocate fr95 to mia.graphApp.readOnlyNotice;
    allocate fr95 to mia.graphApp.arrangementSave;
    allocate fr95 to mia.operation.composeStack;
    allocate fr48 to mia.graphApp.pageFrame;
    allocate nfr12 to mia.webApp.accessControl;
    allocate nfr12 to mia.graphApp.pageFrame;
    allocate nfr13 to mia.graphApp.pageFrame;
    allocate nfr14 to mia.graphApp.pageFrame;
    allocate nfr19 to mia.webApp.accessControl;
    allocate nfr19 to mia.webApp.graphApiV2;
    allocate fr40 to mia.persistence.typeRegistry;
    allocate fr7 to mia.taskRuntime.workflowGraph;
    allocate fr7 to mia.graphApp.graphValidator;
    allocate fr32 to mia.webApp.variantStore;
    allocate fr32 to mia.frontEnd.characterRenderer;
    allocate fr32 to mia.frontEnd.expressionEditor;
    allocate fr32 to mia.taskRuntime.skillStore;
    allocate fr31 to mia.voice.voiceLines;
    allocate fr31 to mia.conversation.expressor;
    allocate fr31 to mia.conversation.scheduleReminders;
    allocate fr31 to mia.frontEnd.audioPlayer;
    allocate fr22 to mia.graphApp.graphView;
    allocate fr22 to mia.graphApp.nodeEditor;
    allocate fr22 to mia.graphApp.versionStore;
    allocate fr22 to mia.graphApp.graphValidator;
    allocate fr7 to mia.graphApp.versionStore;
    allocate nfr6 to mia.webApp.accountService;
    allocate nfr8 to mia.persistence.database;
    allocate nfr7 to mia.taskRuntime.pipelineRunner;
    allocate nfr7 to mia.taskRuntime.modelManager;
    allocate nfr7 to mia.research.reviewRequest;
    allocate nfr8 to mia.persistence.storageLayer;

    // ---------------------------------------------------------------- verification cases
    // Only the requirements whose verification needs more than a unit test are given a case here; the rest are
    // covered by the test suites named in the Trace metadata of the requirement.

    verification def ConversationCheck {
        doc /* Socket tests with a stub model (send, stream, stop, queue, two clients see the same), browser checks at
               360x740, 768x1024 and 1440x900 in both themes, and the manual phone checklist. */
        subject mia : MiaSystem;
        objective { verify fr1; }
        return verdict : VerdictKind;
    }

    verification def VerifyBeforeAssertingCheck {
        doc /* Harness suites hard_checks, computable, verdicts and web_checks; precision of fail flags, false passes,
               coverage per check, agreement with the style verdicts, calibration, and the share of errors that
               verifier and generator have in common. */
        subject mia : MiaSystem;
        objective { verify fr9; }
        return verdict : VerdictKind;
    }

    verification def UntrustedInputCheck {
        doc /* Injected-instruction pages in the research suites, sandbox escape and resource-limit tests, a sandbox
               that is missing must make the script check unavailable (never weaker). */
        subject mia : MiaSystem;
        objective { verify nfr3; }
        return verdict : VerdictKind;
    }

    verification def HonestConfidenceCheck {
        doc /* Review benchmark: hallucinated references must be 0, quote anchoring 100 percent, answerability
               compared with outcomes (calibration plot), contamination stated in every result. */
        subject mia : MiaSystem;
        objective { verify nfr4; }
        return verdict : VerdictKind;
    }

    verification def LiteratureReviewCheck {
        doc /* Tiers 0 to 3 of the review ladder: toy world (offline, in the test suite), textbook level, expert
               reviews, held-out recent reviews. Source recall and precision, violations of the cut-off, conclusion
               agreement, cross-field recall, calls, tokens and seconds, repeated with intervals. Development half
               for tuning, held-out half reported once. */
        subject mia : MiaSystem;
        objective { verify fr11; }
        return verdict : VerdictKind;
    }

    verification def TraceabilityCheck {
        doc /* A recorded run is replayed into its graph and reproduced offline; the new graph equals the old one;
               a broken log is reported, never turned into a wrong graph; a token fed to the writer does not
               appear in the log. */
        subject mia : MiaSystem;
        objective { verify fr16; }
        return verdict : VerdictKind;
    }

    verification def PrivacyCheck {
        doc /* Strict content security policy; a browser test that records every request the page makes and finds
               none outside the host; the web log lists every query that left the machine. */
        subject mia : MiaSystem;
        objective { verify nfr5; }
        return verdict : VerdictKind;
    }

    verification def EditPlusWritePathCheck {
        doc /* G-V4.EDITPLUS (HR-015 to HR-017): route 14 through IF-104 v3's golden 11 and 12 as corrected (D-673, D-800) on both v3
               mocks and on the files and PostgreSQL backends; every write route with a copy set, on a files live store and on a
               throw-away postgres:16 live store, each with a files copy: the write in the live store, the written graph in the copy
               when the write answers (`copy: "moved"`) or behind with the lock held (`copy: "behind"`), 503 and nothing written
               with the live store unreachable; the page on the v3 JS mock and in Firefox; SMOKE-EDITPLUS-001 on a throw-away
               database (D-781); the living MVP's release folder unchanged by its writes (REQ-OPR-013). Exact, no statistical rule. */
        subject mia : MiaSystem;
        objective { verify fr74; verify fr94; verify fr95; }
        return verdict : VerdictKind;
    }

    verification def ReplayAgreesWithBackendCheck {
        doc /* G-V4.REPLAY (D-691, HR-005, HR-010, HR-012): the page's playback and difference modules run under Node against apply_change
               and derive of graph_api_v2.py on every record and every ordered pair of versions of IF-104 v3's golden store, and on the 20
               seeded graphs (seeds 1 to 20, D-699) kept through route 9 on the files store; every version boundary and end identical, every
               version explained by a chained record or a named jump; the same playback after a move to PostgreSQL and back. Exact, no
               statistical rule. */
        subject mia : MiaSystem;
        objective { verify fr78; verify fr79; verify nfr20; verify fr81; }
        return verdict : VerdictKind;
    }

    verification def ReviewContextReadsCheck {
        doc /* G-V4.REVIEWCTX (HR-009 to HR-019): the registry chooses the graph for each of five questions and five consumers on a fake store and a
               scripted model; the prompt holds the confirmed items and the two headings and never an item marked proposed; the failure cases
               end done with an empty paragraph; the run record names graph and version; the limits of the skill files; a new field joins as
               one graph and one registry item with no file of library and skills changed; the changed files hold no program file. Exact, no
               statistical rule; SMOKE-REVIEWCTX-001 reads a copy of the owner's store. */
        subject mia : MiaSystem;
        objective { verify fr122; verify fr123; verify fr124; verify fr125; verify fr126; verify fr127; verify nfr031; verify nfr033; verify nfr035; }
        return verdict : VerdictKind;
    }

    verification def ContainerPerNodeCheck {
        doc /* Each node's container starts alone against the mocks of its neighbours and all together by the
               compose stack; the frontend files are served by the backend container. */
        subject mia : MiaSystem;
        objective { verify nfr9; }
        return verdict : VerdictKind;
    }
}

// BEGIN GENERATED: node requirements (tools/gen_node_requirements_model.py, task T-14) - do not edit by hand
package MIA_NodeRequirements {
    private import MIA_Common::*;
    private import MIA_Architecture::*;
    private import MIA_Requirements::*;
    private import MIA_AgentView::*;     // subjects that are agent-view steps (G-V4.CTXQUALITY: ReviewComparison, CoverageJudge, PairJudge)

    requirement def <'REQ-CLV-001'> ChatViewWithSenderAndStreaming_Clv001 {
        subject s : WebFrontEnd;
        doc /* When a user sends a message, the Chat and login views shall show the message with its sender and the answer as it arrives, sentence by sentence (IF-101). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-002'> StopAndQueuePosition_Clv002 {
        subject s : WebFrontEnd;
        doc /* While a message waits, the Chat and login views shall show its position in the queue and offer a stop button for the running answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-003'> SharedHistoryAfterReload_Clv003 {
        subject s : WebFrontEnd;
        doc /* When the page loads or reloads, the Chat and login views shall show the shared history from IF-101 and add every new message live. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-004'> ConnectionStateAndDrafts_Clv004 {
        subject s : WebFrontEnd;
        doc /* While the connection is lost, the Chat and login views shall show the connection state, reconnect by itself and keep the unsent draft. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-005'> RegenerateAndSpeakAgain_Clv005 {
        subject s : WebFrontEnd;
        doc /* When a user asks for it, the Chat and login views shall request a regenerated last answer or the spoken form of any answer through IF-101. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-006'> ChatWithoutTheCharacter_Clv006 {
        subject s : WebFrontEnd;
        doc /* If the character cannot load, then the Chat and login views shall keep the chat usable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-007'> CharacterAsStage_Clv007 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show the character filling the window with the chat as a side panel on wide screens and a bottom sheet on phones, collapsible to the character and a caption of the last answer. */
        @Trace { :>> verifiedBy = (HowVerified::demonstration); }
    }
    requirement def <'REQ-CLV-008'> StatusLineAndAccountOfATask_Clv008 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show the status line with mood and activity and open for an answer of a task the step-by-step account delivered by the backend. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-CLV-009'> EditorsForExpressionsGesturesAndPersona_Clv009 {
        subject s : WebFrontEnd;
        doc /* When a user saves the persona, the Chat and login views shall send it as data and show a change saved by another user without a reload. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-010'> VotingControlsAndScore_Clv010 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall offer a plus and a minus on answers, reactions and behaviours with their category, and show the scores per category and overall over time. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-CLV-011'> TasksMemosAndMemoryViews_Clv011 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show all tasks, memos and memory records and let a logged-in user change or delete each of them; a task shows its due time, and the user can set, change or clear it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-012'> SourceTrustEdit_Clv012 {
        subject s : WebFrontEnd;
        doc /* When a user edits the trust value of a source, the Chat and login views shall send the edit with the source id. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-013'> VariantLabel_Clv013 {
        subject s : WebFrontEnd;
        doc /* While a workflow with a character variant runs, the Chat and login views shall show a small label with the variant name in the chat and pass the variant to the Character view (IF-111). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-014'> LoginViewsAndPasswordChange_Clv014 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall offer the login, the change of the user's own password and the account of a kept session. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-015'> LoginPageStatesVisibility_Clv015 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall state on the login page that everything is visible to all users. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CLV-016'> AccessibilityAndDevices_Clv016 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall be usable by keyboard and screen reader in a dark and a light theme with reduced motion at widths from 320 to 2560 px in current Chrome, Firefox and Safari (iOS 16 and later), with touch targets of at least 44 px. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-CLV-017'> NoRequestLeavesTheHost_Clv017 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall load no resource from outside the host. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-018'> PasswordOverASecureChannel_Clv018 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall send a password only over HTTPS or to localhost. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-019'> PlainStack_Clv019 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall be plain HTML, CSS and ES modules without a build step or a UI framework. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CLV-020'> DeliveredByTheBackend_Clv020 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall consist of static files that the backend container serves. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-021'> UseIF101Only_Clv021 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall talk to the Backend only through the interface IF-101 as specified in contracts/IF-101-chat-api.md. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-022'> Logout_Clv022 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall offer a logout that ends the session at the server, closes the socket and shows the login. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-023'> StatusCardOfATask_Clv023 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show each running task on one status card that is updated in place from the event task_status with the phase, every budget as used and limit and every count the task reports, offer pause, resume and stop on it, and keep the card with the final figures after the task has ended. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-024'> FilesList_Clv024 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall list the files of the run shown in the Full run part of the Skill run view with name, size, time and task, offer each as a download, show a new file without a reload from the event files_changed, and offer no way to delete a file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-030'> RunHeader_Clv030 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show in the header line of the Skill run view the skill name, the start time and the state of the run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-031'> PhasesOfARun_Clv031 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show the declared phases of a run as pills in the Skill run view and mark the current phase and the phase of a failure or stop. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-032'> BudgetsAndCountsOfARun_Clv032 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show every budget that the run reports as used and limit and every count that it reports in the Skill run view, updated in place from the event task_status. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-033'> ControlsOfARun_Clv033 {
        subject s : WebFrontEnd;
        doc /* When the user presses pause, resume or stop in the Skill run view, the Chat and login views shall send that request once to IF-101 and show the state the backend reports. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-034'> RunThatIsShown_Clv034 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show in the Skill run view the run that the backend names as shown (REQ-WFM-134). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-035'> ReasonOfAFailedOrStoppedRun_Clv035 {
        subject s : WebFrontEnd;
        doc /* When a run fails or is stopped, the Chat and login views shall show its reason in one line in the strip of the Skill run view. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-036'> FullRunPart_Clv036 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall keep the Full run part of the Skill run view collapsed until opened, at most the user's share of the viewport height (default 34 %), scrolling inside. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-037'> LinkFromTheChat_Clv037 {
        subject s : WebFrontEnd;
        doc /* When the user follows a chat link to the Skill run view, the Chat and login views shall open the Full run part of the linked run and bring the view into sight. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-038'> RunAfterAReload_Clv038 {
        subject s : WebFrontEnd;
        doc /* When the page loads, the Chat and login views shall show in the Skill run view the run that the backend names as shown, with its final figures if it has ended. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-039'> ViewWithoutARun_Clv039 {
        subject s : WebFrontEnd;
        doc /* While the backend names no run, the Chat and login views shall show in the Skill run view the text that no skill has run yet and no control. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-040'> LayoutOnAWideScreen_Clv040 {
        subject s : WebFrontEnd;
        doc /* Where the window is wider than 820 px, the Chat and login views shall place the character box left, the chat right and the Skill run view as a strip below both, without overlap. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-CLV-041'> HeightOfTheStrip_Clv041 {
        subject s : WebFrontEnd;
        doc /* Where the window is wider than 820 px, the Chat and login views shall keep the Skill run view strip, Full run part closed, at most the user's viewport height share (default 16 %). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-042'> LayoutOnAPhone_Clv042 {
        subject s : WebFrontEnd;
        doc /* Where the window is at most 820 px wide, the Chat and login views shall stack the character box, the chat and the Skill run view in this order, every control at least 44 px. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-043'> TextsOfARunAreText_Clv043 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show every text of a run (result, material found, answers, reason) as plain text that starts no action and loads nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-044'> ElementsOfASkill_Clv044 {
        subject s : WebFrontEnd;
        doc /* Where a run reports elements of its own, the Chat and login views shall show each as a label with its text in the strip of the Skill run view beside the common ones. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-045'> SizesSetByTheUser_Clv045 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall let the user set the viewport height share of the strip (12 to 40 %) and of the Full run part (20 to 60 %). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-046'> SizesKeptInTheBrowser_Clv046 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall keep the two shares in the browser, apply them at every load and use 16 % and 34 % when none is kept or the browser refuses to store. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-047'> StripContentThatDoesNotFit_Clv047 {
        subject s : WebFrontEnd;
        doc /* When the content of the strip does not fit its height, the Chat and login views shall scroll the content inside the strip and not move the page. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-048'> ReportPartInTheFullRun_Clv048 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show in the Full run of the Skill run view an expandable part Report, whose summary line says the state of the run, that shows the run report of the run that is shown, and that has the download link of its file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-049'> LinksInTheReport_Clv049 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall render the run report with the Markdown renderer of the messages, so that an http or https address is a link that opens in a new tab with `rel="noopener noreferrer"` and an address of any other kind stays text. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-050'> ReportPartBeforeTheEndOfTheRun_Clv050 {
        subject s : WebFrontEnd;
        doc /* While the run that is shown has no report, the Chat and login views shall show in the Report part the sentence that the report comes when the run ends, and no download link. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-051'> ReportFileThatIsGone_Clv051 {
        subject s : WebFrontEnd;
        doc /* Where the run report named in the run record is no longer in the files volume, the Chat and login views shall show in the Report part the sentence that the file was removed, and no download link. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-052'> NoActiveContentFromTheReport_Clv052 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall let no image, script, style, form, frame or event handler of a run report come into the page, and shall make no request to another host when they show it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-053'> LiveLineIsTheLastElementOfTheChat_Clv053 {
        subject s : WebFrontEnd;
        doc /* While the page holds a status line of a run, the Chat and login views shall show the line as the last element of the chat, below every message. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-054'> LiveLineIsRemovedWhenCleared_Clv054 {
        subject s : WebFrontEnd;
        doc /* When the Chat agent clears the status line of a run, the Chat and login views shall remove the line from the chat. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CLV-055'> TextsOfTheLiveLineInTheLanguageOfThePage_Clv055 {
        subject s : WebFrontEnd;
        doc /* The Chat and login views shall show the status line texts `working` and `waiting for your answer` in the language of the page, and any other text of the line as it is. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHV-001'> ChatWithoutTheCharacter_Chv001 {
        subject s : WebFrontEnd;
        doc /* If the Character view cannot load, then it shall report the failure to the Chat and login views through IF-111 and stay hidden. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHV-002'> OneExpressionAPI_Chv002 {
        subject s : WebFrontEnd;
        doc /* The Character view shall drive the character only through one central expression API reached by a message bridge. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-CHV-003'> LivingCharacter_Chv003 {
        subject s : WebFrontEnd;
        doc /* While the character speaks, the Character view shall move its mouth with the audio, blend expressions smoothly, blink and play idle motion. */
        @Trace { :>> verifiedBy = (HowVerified::demonstration); }
    }
    requirement def <'REQ-CHV-004'> MoodShownByTheMoodMap_Chv004 {
        subject s : WebFrontEnd;
        doc /* When the mood changes, the Character view shall show the expression and gesture of the mood map for it, and neutral for an unknown mood. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHV-005'> EditorsForExpressionsGesturesAndPersona_Chv005 {
        subject s : WebFrontEnd;
        doc /* When a user saves an expression, gesture, background, mood phrase or emotion, the Character view shall send it as data and show a change saved by another user without a reload. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHV-006'> ShockedReaction_Chv006 {
        subject s : WebFrontEnd;
        doc /* When a user gives a minus, the Character view shall show the shocked expression and play the shocked line sent by the backend. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHV-007'> CharacterModelSelection_Chv007 {
        subject s : WebFrontEnd;
        doc /* When a user selects a VRoid model, the Character view shall load it and list the presets and gestures it cannot map. */
        @Trace { :>> verifiedBy = (HowVerified::demonstration, HowVerified::test); }
    }
    requirement def <'REQ-CHV-008'> VariantLabel_Chv008 {
        subject s : WebFrontEnd;
        doc /* When the Chat and login views pass a variant (IF-111), the Character view shall show the character in that variant, and in the chat's variant otherwise. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHV-009'> AccessibilityAndDevices_Chv009 {
        subject s : WebFrontEnd;
        doc /* While the user prefers reduced motion, the Character view shall reduce its idle motion. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-CHV-010'> FrameRate_Chv010 {
        subject s : WebFrontEnd;
        doc /* While the character is shown, the Character view shall render at 30 frames per second or more on a phone inside the network and on a desktop browser. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-CHV-011'> NoRequestLeavesTheHost_Chv011 {
        subject s : WebFrontEnd;
        doc /* The Character view shall load no resource from outside the host. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHV-012'> CharacterInASecureContext_Chv012 {
        subject s : WebFrontEnd;
        doc /* The Character view shall load the character only on localhost or over HTTPS. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHV-013'> PlainStack_Chv013 {
        subject s : WebFrontEnd;
        doc /* The Character view shall be a Godot 4.6.1 web export in the Compatibility renderer. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CHV-014'> DeliveredByTheBackend_Chv014 {
        subject s : WebFrontEnd;
        doc /* The Character view shall consist of static files that the backend container serves. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VPB-001'> VoicePlayback_Vpb001 {
        subject s : WebFrontEnd;
        doc /* When audio for a sentence arrives, the Voice playback shall play the sentences in order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VPB-002'> MuteAndStopPerUser_Vpb002 {
        subject s : WebFrontEnd;
        doc /* When a user mutes or stops the voice, the Voice playback shall silence it on that device only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VPB-003'> VoiceLines_Vpb003 {
        subject s : WebFrontEnd;
        doc /* When the backend sends a voice line, the Voice playback shall play it, and if its audio file is missing, skip it and report it through the IF-112 callback `onLineError`; no event goes to the backend. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VPB-004'> NoRequestLeavesTheHost_Vpb004 {
        subject s : WebFrontEnd;
        doc /* The Voice playback shall load no resource from outside the host. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VPB-005'> DeliveredByTheBackend_Vpb005 {
        subject s : WebFrontEnd;
        doc /* The Voice playback shall consist of static files that the backend container serves. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VPB-006'> SpeakAgainAfterAStopIsHeard_Vpb006 {
        subject s : WebFrontEnd;
        doc /* When a user asks to speak an answer again, the Voice playback shall play the lines that follow, also within 3 seconds after a stop. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-001'> ChatViewWithSenderAndStreaming_Fe001 {
        subject s : WebFrontEnd;
        doc /* When a user sends a message, the Web Frontend shall show the message with its sender and the answer as it arrives, sentence by sentence (IF-101). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-002'> StopAndQueuePosition_Fe002 {
        subject s : WebFrontEnd;
        doc /* While a message waits, the Web Frontend shall show its position in the queue and offer a stop button for the running answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-003'> SharedHistoryAfterReload_Fe003 {
        subject s : WebFrontEnd;
        doc /* When the page loads or reloads, the Web Frontend shall show the shared history from IF-101 and add every new message live. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-004'> ConnectionStateAndDrafts_Fe004 {
        subject s : WebFrontEnd;
        doc /* While the connection is lost, the Web Frontend shall show the connection state, reconnect by itself and keep the unsent draft. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-005'> RegenerateAndSpeakAgain_Fe005 {
        subject s : WebFrontEnd;
        doc /* When a user asks for it, the Web Frontend shall request a regenerated last answer or the spoken form of any answer through IF-101. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-006'> ChatWithoutTheCharacter_Fe006 {
        subject s : WebFrontEnd;
        doc /* If the character cannot load, then the Web Frontend shall keep the chat usable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-007'> CharacterAsStage_Fe007 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall show the character filling the window with the chat as a side panel on wide screens and a bottom sheet on phones, collapsible to the character and a caption of the last answer. */
        @Trace { :>> verifiedBy = (HowVerified::demonstration); }
    }
    requirement def <'REQ-FE-008'> OneExpressionAPI_Fe008 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall drive the character only through one central expression API reached by a message bridge. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-FE-009'> LivingCharacter_Fe009 {
        subject s : WebFrontEnd;
        doc /* While the character speaks, the Web Frontend shall move its mouth with the audio, blend expressions smoothly, blink and play idle motion. */
        @Trace { :>> verifiedBy = (HowVerified::demonstration); }
    }
    requirement def <'REQ-FE-010'> MoodShownByTheMoodMap_Fe010 {
        subject s : WebFrontEnd;
        doc /* When the mood changes, the Web Frontend shall show the expression and gesture of the mood map for it, and neutral for an unknown mood. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-011'> VoicePlayback_Fe011 {
        subject s : WebFrontEnd;
        doc /* When audio for a sentence arrives, the Web Frontend shall play the sentences in order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-012'> MuteAndStopPerUser_Fe012 {
        subject s : WebFrontEnd;
        doc /* When a user mutes or stops the voice, the Web Frontend shall silence it on that device only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-013'> VoiceLines_Fe013 {
        subject s : WebFrontEnd;
        doc /* When the backend sends a voice line, the Web Frontend shall play it, and if its audio file is missing, skip it and report it in the page (IF-112 callback); no event goes to the backend. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-014'> StatusLineAndAccountOfATask_Fe014 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall show the status line with mood and activity and open for an answer of a task the step-by-step account delivered by the backend. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-FE-015'> EditorsForExpressionsGesturesAndPersona_Fe015 {
        subject s : WebFrontEnd;
        doc /* When a user saves an expression, gesture, background, mood phrase, emotion or the persona, the Web Frontend shall send it as data, and show a change saved by another user without a reload. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-016'> VotingControlsAndScore_Fe016 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall offer a plus and a minus on answers, reactions and behaviours with their category, and show the scores per category and overall over time. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-FE-017'> ShockedReaction_Fe017 {
        subject s : WebFrontEnd;
        doc /* When a user gives a minus, the Web Frontend shall show the shocked expression and play the shocked line sent by the backend. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-018'> TasksMemosAndMemoryViews_Fe018 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall show all tasks, memos and memory records and let a logged-in user change or delete each of them. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-019'> SourceTrustEdit_Fe019 {
        subject s : WebFrontEnd;
        doc /* When a user edits the trust value of a source, the Web Frontend shall send the edit with the source id. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-020'> CharacterModelSelection_Fe020 {
        subject s : WebFrontEnd;
        doc /* When a user selects a VRoid model, the Web Frontend shall load it and list the presets and gestures it cannot map. */
        @Trace { :>> verifiedBy = (HowVerified::demonstration, HowVerified::test); }
    }
    requirement def <'REQ-FE-021'> VariantLabel_Fe021 {
        subject s : WebFrontEnd;
        doc /* While a workflow with a character variant runs, the Web Frontend shall show the variant on the character and a small label in the chat. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-022'> LoginViewsAndPasswordChange_Fe022 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall offer the login, the change of the user's own password and the account of a kept session. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-023'> LoginPageStatesVisibility_Fe023 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall state on the login page that everything is visible to all users. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-FE-024'> AccessibilityAndDevices_Fe024 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall be usable by keyboard and screen reader in a dark and a light theme with reduced motion at widths from 320 to 2560 px in current Chrome, Firefox and Safari (iOS 16 and later), with touch targets of at least 44 px. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-FE-025'> FrameRate_Fe025 {
        subject s : WebFrontEnd;
        doc /* While the character is shown, the Web Frontend shall render at 30 frames per second or more on a phone inside the network and on a desktop browser. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-FE-026'> NoRequestLeavesTheHost_Fe026 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall load no resource from outside the host. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-027'> CharacterInASecureContext_Fe027 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall load the character only on localhost or over HTTPS. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-028'> PasswordOverASecureChannel_Fe028 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall send a password only over HTTPS or to localhost. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-029'> PlainStack_Fe029 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall be plain HTML, CSS and ES modules without a build step or a UI framework, with the character as a Godot 4.6.1 web export in the Compatibility renderer. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-FE-030'> DeliveredByTheBackend_Fe030 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall consist of static files that the backend container serves. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-031'> Logout_Fe031 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall let a signed-in user log out. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-FE-032'> SkillRunView_Fe032 {
        subject s : WebFrontEnd;
        doc /* The Web Frontend shall show the status, phases, budgets, controls, answers, full result and files of a skill run in the Skill run view, apart from the chat. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-API-001'> ChatEventsAndStreaming_Api001 {
        subject s : WebApplication;
        doc /* When a logged-in user sends a message, the API and accounts shall hand it to the chat agent through IF-201 and relay the events of the answer to every connected browser (IF-101). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-002'> ChangesReachAllDevices_Api002 {
        subject s : WebApplication;
        doc /* When shared data changes in the Database, the API and accounts shall push the change to every connected device through IF-101. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-003'> LoginAndSession_Api003 {
        subject s : WebApplication;
        doc /* When a user gives the correct account and password, the API and accounts shall open a session for that device. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-004'> ThrottledFailedLogins_Api004 {
        subject s : WebApplication;
        doc /* If 5 logins of an account have failed within one minute, then the API and accounts shall refuse every further login of that account, also with the right password, until fewer than 5 of its failed logins are younger than one minute. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-005'> PasswordHandling_Api005 {
        subject s : WebApplication;
        doc /* The API and accounts shall store only salted slow hashes of passwords and write no password to any log. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'REQ-API-006'> OwnPasswordAndOwnerOnlyAccounts_Api006 {
        subject s : WebApplication;
        doc /* The API and accounts shall let a user change their own password and let only the owner create an account. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-007'> EveryRequestAuthenticated_Api007 {
        subject s : WebApplication;
        doc /* The API and accounts shall authenticate every request by an account, check the origin and limit message rates per user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-008'> PasswordsOnlyOverASecureChannel_Api008 {
        subject s : WebApplication;
        doc /* If a password arrives over plain HTTP from an address other than localhost, then the API and accounts shall refuse it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-009'> AttributionOfChanges_Api009 {
        subject s : WebApplication;
        doc /* When shared data changes, the API and accounts shall record the account that made the change. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-010'> EverythingVisibleToAllUsers_Api010 {
        subject s : WebApplication;
        doc /* The API and accounts shall give every logged-in user the same access to all data and apply a change to all users at once, without roles. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-011'> PythonVersions_Api011 {
        subject s : WebApplication;
        doc /* The Backend shall run every one of its parts on Python 3.12. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-012'> StateOnlyThroughTheStorageInterface_Api012 {
        subject s : WebApplication;
        doc /* The API and accounts shall keep and read accounts only through the storage interface IF-102. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-API-013'> ServeTheFrontend_Api013 {
        subject s : WebApplication;
        doc /* The API and accounts shall serve the files of the Web Frontend and run in the Backend container. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-014'> WorkflowAndGraphAPI_Api014 {
        subject s : WebApplication;
        doc /* The API and accounts shall route the requests of IF-104 under the session of the Backend to the workflow library through IF-203. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-015'> RealiseIF101_Api015 {
        subject s : WebApplication;
        doc /* The API and accounts shall realise the interface IF-101 of the Backend as specified in contracts/IF-101-chat-api.md. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-016'> RealiseTheRoutesOfIF104_Api016 {
        subject s : WebApplication;
        doc /* The API and accounts shall realise the routes of the interface IF-104 of the Backend as specified in contracts/IF-104-graph-api.md. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-017'> Logout_Api017 {
        subject s : WebApplication;
        doc /* The API and accounts shall end a session on request, drop its connected sockets and refuse it afterwards. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-018'> StoreNamedByTheConfiguration_Api018 {
        subject s : WebApplication;
        doc /* The API and accounts shall read and write the graphs of IF-104 v2 in the file store or in the PostgreSQL store that its store setting names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-019'> WithoutAStoreSetting_Api019 {
        subject s : WebApplication;
        doc /* Where the configuration names no store, the API and accounts shall use the file store in the data folder it uses today. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-020'> UnknownStoreSetting_Api020 {
        subject s : WebApplication;
        doc /* If the store setting names neither the file store nor a PostgreSQL address, then the API and accounts shall refuse to start and name the setting and its value. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-021'> WhichStoreIsRead_Api021 {
        subject s : WebApplication;
        doc /* When a logged-in account asks for the store, the API and accounts shall answer the kind of store it reads and whether that store answers now. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-022'> LiveAndCopyFieldsFixedUntilTRANSFER_Api022 {
        subject s : WebApplication;
        doc /* While no copy of the live store exists (until G-V4.GRAPHSTORE.TRANSFER), the API and accounts shall answer the store with `shown` live, `live_reachable` equal to `reachable` and a lag of no graphs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-023'> ListOfGraphs_Api023 {
        subject s : WebApplication;
        doc /* When a logged-in account asks for the graphs, the API and accounts shall answer every stored graph sorted by ID, with its kind, current version, author, time, description and counts of steps and connections. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-024'> OneGraphInOneVersion_Api024 {
        subject s : WebApplication;
        doc /* When a logged-in account asks for a graph, the API and accounts shall answer the asked version, by default the current one, with its number, author and time and the current version's number. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-025'> VersionsOfAGraph_Api025 {
        subject s : WebApplication;
        doc /* When a logged-in account asks for the versions of a graph, the API and accounts shall answer every stored version oldest first with its number, author and time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-026'> WhatCannotBeDrawn_Api026 {
        subject s : WebApplication;
        doc /* When the API and accounts answers a graph, it shall name every connection to a missing step and every step ID used twice, keeping all steps and connections in the answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-027'> KindAndMarksOfEachStep_Api027 {
        subject s : WebApplication;
        doc /* When the API and accounts answers a workflow graph, it shall give each step's kind and, for a processing or loop-controlling step, its toolbox trust, lifecycle, reason and whether it holds code. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-028'> ChangedSinceTrustedUntilCODE_Api028 {
        subject s : WebApplication;
        doc /* While no trusted content of steps is recorded (until G-V4.GRAPHAPI.CODE), the API and accounts shall answer `changed_since_trusted` false for every processing and loop-controlling step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-029'> TextExactlyAsStored_Api029 {
        subject s : WebApplication;
        doc /* The API and accounts shall answer the IDs, names and values of a graph exactly as stored, without escaping, shortening or interpreting them. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-030'> TheProviderOfIF104V2_Api030 {
        subject s : WebApplication;
        doc /* The API and accounts shall offer the routes of IF-104 v2 under `/api/v2` beside the unchanged IF-104 v1 routes, in the web application and through `graph_api_v2.create_app(backend, accounts_store, store, allowed_origins)`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-031'> RuleReportOfAWorkingCopy_Api031 {
        subject s : WebApplication;
        doc /* When the owner sends a graph to the check route, the API and accounts shall answer the IF-301 v4 rule report of the sent steps and connections under the stored graph's kind. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-032'> AChangeIsANewVersion_Api032 {
        subject s : WebApplication;
        doc /* When the owner saves a graph that differs from its current version and keeps every rule, the API and accounts shall store it as a new version authored by the owner's account. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-033'> AnUnchangedSaveWritesNothing_Api033 {
        subject s : WebApplication;
        doc /* When the owner saves a graph equal in content to its current version, the API and accounts shall write no version and no record of changes and answer the current version as unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-034'> AStaleVersionIsRefused_Api034 {
        subject s : WebApplication;
        doc /* If the owner saves with an expected version that is not the current one, then the API and accounts shall refuse with `conflict` naming the current version and write nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-035'> ABrokenRuleIsRefused_Api035 {
        subject s : WebApplication;
        doc /* If a saved or restored graph breaks a rule of its kind, then the API and accounts shall refuse with `rules_broken` and the full rule report of IF-301 v4, and write nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-036'> ARefusedRecordCheck_Api036 {
        subject s : WebApplication;
        doc /* If the store's record check refuses a saved or restored graph, then the API and accounts shall refuse with `refused` naming the rule and its detail, and write nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-037'> RecordOfChangesDerived_Api037 {
        subject s : WebApplication;
        doc /* When the owner saves a changed graph without entries, the API and accounts shall record with the new version the entries that lead from the current version to it, as kind `derived`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-038'> EditorEntriesChecked_Api038 {
        subject s : WebApplication;
        doc /* When the owner saves a graph with entries, the API and accounts shall record them as kind `editor` only if playing them back on the current version gives the saved graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-051'> EntriesThatDoNotGiveTheGraph_Api051 {
        subject s : WebApplication;
        doc /* If the entries sent with a save do not give the saved graph when played back on the current version, then the API and accounts shall refuse the save with `changes_do_not_match`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-039'> RecordWrittenOnce_Api039 {
        subject s : WebApplication;
        doc /* When the API and accounts writes a record of changes, it shall write it only for a new graph version and only after checking that no record with its ID exists. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-040'> AVersionWithoutItsRecord_Api040 {
        subject s : WebApplication;
        doc /* If the record of changes cannot be written after a new version is stored, then the API and accounts shall keep the version, answer `logged` false, and list that version as made before the record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-041'> RestoreAsANewVersion_Api041 {
        subject s : WebApplication;
        doc /* When the owner restores an earlier version, the API and accounts shall store its content as a new version with a record of kind `restore` holding one entry, and keep every earlier version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-042'> ChangesOfEveryVersion_Api042 {
        subject s : WebApplication;
        doc /* When a logged-in account asks for the changes of a graph, the API and accounts shall answer one item per version, oldest first, with its record or marked as made before the record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-043'> ReadTheArrangement_Api043 {
        subject s : WebApplication;
        doc /* When a logged-in account asks for the arrangement of a graph, the API and accounts shall answer the saved places with their version, author and time, or no places when none is saved. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-044'> SaveTheArrangement_Api044 {
        subject s : WebApplication;
        doc /* When the owner saves an arrangement, the API and accounts shall store the places of the graph's steps, rounded to whole numbers, as the one arrangement record of that graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-045'> ASessionForEveryV2Route_Api045 {
        subject s : WebApplication;
        doc /* If a request to a route of IF-104 v2 has no valid session, then the API and accounts shall refuse it with `unauthenticated` and change nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-046'> ChangesByTheOwnerOnly_Api046 {
        subject s : WebApplication;
        doc /* If an account other than the owner calls an IF-104 v2 route that checks or changes a graph or an arrangement, then the API and accounts shall refuse it with `not_owner`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-047'> AForeignOriginIsRefused_Api047 {
        subject s : WebApplication;
        doc /* If a request that changes something through IF-104 v2 comes from an origin that is not allowed, then the API and accounts shall refuse it with `bad_origin` and change nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-048'> AMalformedRequest_Api048 {
        subject s : WebApplication;
        doc /* If a check, save or arrangement request lacks a field of IF-104 v2, has `nodes` or `edges` that are not lists, has a connection without a text `id`, or has a place that is not a pair of numbers, then the API and accounts shall refuse it with `invalid` naming the field; a value of another wrong type shall be refused by the check that meets it (`conflict`, `changes_do_not_match`, `refused` or `rules_broken`), and no malformed request shall write anything or end in a server error. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-049'> AnUnknownGraphOrVersion_Api049 {
        subject s : WebApplication;
        doc /* If a request names a graph or a version that is not stored, then the API and accounts shall refuse it with `not_found`, naming `version` for a version, and change nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-050'> TheStoreDoesNotAnswer_Api050 {
        subject s : WebApplication;
        doc /* If the store cannot be reached, then the API and accounts shall answer every graph route of IF-104 v2 with `store_unreachable` and change nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-060'> GraphsReadFromTheCopy_Api060 {
        subject s : WebApplication;
        doc /* Where the configuration names a copy folder, the API and accounts shall read the graphs of IF-104 v2 from the copy. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-061'> AutoSyncOffUnlessAsked_Api061 {
        subject s : WebApplication;
        doc /* Where the configuration does not switch AutoSync on, the API and accounts shall run no sync at start or stop. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-062'> AutoSyncAtStartAndAtAnOrderlyStop_Api062 {
        subject s : WebApplication;
        doc /* While AutoSync is switched on, the API and accounts shall run the sync before it answers the first request and after it has answered the last one at an orderly stop. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-063'> AnUnreachableLiveStoreDoesNotStopTheStart_Api063 {
        subject s : WebApplication;
        doc /* If the live store does not answer when AutoSync runs, then the API and accounts shall go on with the copy and report that the sync did not run, naming the live store. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-064'> TheStoreAnswerWhileACopyIsSet_Api064 {
        subject s : WebApplication;
        doc /* While a copy is set, the API and accounts shall answer the store with `shown` copy, `live_reachable` as the live store answers now, and the lag of the copy, which is no graphs since null while the live store does not answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-065'> ACopyMIACannotRead_Api065 {
        subject s : WebApplication;
        doc /* If the copy folder holds a set of a newer format than MIA knows, then the API and accounts shall read the graphs from the live store, answer the store with `shown` live, and log one line naming the copy and its format. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-066'> WritesGoToTheLiveStore_Api066 {
        subject s : WebApplication;
        doc /* While a copy is set, the API and accounts shall write every change of a write route of IF-104 v3 to the live store and none to the copy directly. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-069'> TheKindsAnswer_Api069 {
        subject s : WebApplication;
        doc /* When a logged-in account asks route 12 `kinds` of IF-104 v3, the API and accounts shall answer one profile per kind of IF-301 `kinds()` with its `rules` and `runs`, and the `unknown_reason`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-070'> TheProfileOfTheWorkflowKind_Api070 {
        subject s : WebApplication;
        doc /* The API and accounts shall describe the kind `workflow` in the kinds answer as editable, with the closed types `data`, `transform` and `master` described as in IF-104 v3 golden 9. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-071'> AKindWithoutADescriptionIsNotEditable_Api071 {
        subject s : WebApplication;
        doc /* Where a kind of IF-301 `kinds()` has no profile in the API and accounts, the kinds answer shall give it `editable: false` with the reason "The editor has no description of this kind of graph." */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-072'> TheContextKindUntilCONTEXTSMerge_Api072 {
        subject s : WebApplication;
        doc /* While G-V4.CONTEXT's profile is not merged, the API and accounts shall give the kind `context` in the kinds answer `editable: false` with the reason "Editing context graphs comes with G-V4.CONTEXT." */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-073'> TheToolboxAnswer_Api073 {
        subject s : WebApplication;
        doc /* When a logged-in account asks route 13 `toolbox` of IF-104 v3, the API and accounts shall answer every toolbox entry not retired, sorted by ID, with trust, lifecycle and the controller flag. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-074'> AKeepOrRestoreOfAnUnknownKindIsRefused_Api074 {
        subject s : WebApplication;
        doc /* If a save or restore names a stored graph of a kind missing from the kinds answer, then the API and accounts shall refuse it with 422 `unknown_kind` naming the kind, before checking the body. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-075'> AKeepOrRestoreOfAKindThatIsNotEditableIsRefused_Api075 {
        subject s : WebApplication;
        doc /* If a save or restore names a stored graph whose kind is not editable, then the API and accounts shall refuse it with 422 `not_editable` naming the kind and reason, before checking the body. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-076'> HeaderFieldsOfAWorkflowGraphAreRefused_Api076 {
        subject s : WebApplication;
        doc /* If a check or save sends `categories`, `relations` or `budget` for a graph whose kind has no header fields, then the API and accounts shall refuse it with 400 `bad_request` naming the field. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-077'> HeaderChangesAsEntries_Api077 {
        subject s : WebApplication;
        doc /* When a save without the editor's entries changes the description or a header field, the API and accounts shall derive one `change_header` entry per changed field, after the step and connection entries. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-078'> TheEditorSEntriesMustCoverTheHeader_Api078 {
        subject s : WebApplication;
        doc /* If the editor's entries of a save, played back on the current version, do not give the sent description and header fields, then the API and accounts shall refuse it with 422 `changes_do_not_match`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-067'> TheEditorProfileOfTheContextKind_Api067 {
        subject s : WebApplication;
        doc /* The API and accounts shall describe the kind `context` in the `kinds` answer as editable, with step types from the header, a required source note per item and a required relation from the header. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-068'> TheHeaderInTheGraphBody_Api068 {
        subject s : WebApplication;
        doc /* When the check or save route of IF-104 v3 receives a context graph, the backend shall take its `categories`, `relations` and `budget` when sent and keep the stored ones when not sent. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-096'> AStepCopiedAsANewVersionOfTheTarget_Api096 {
        subject s : WebApplication;
        doc /* When the owner copies a step into another graph of the same, editable kind, the API and accounts shall store a deep copy of the step without connections as a new version of the target. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-097'> OneAddStepEntryInTheTargetSRecord_Api097 {
        subject s : WebApplication;
        doc /* When the API and accounts store a copied step, they shall write one record of kind `editor` with one `add_step` entry for the new version of the target. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-098'> TwoKindsRefusedFirst_Api098 {
        subject s : WebApplication;
        doc /* If the two graphs of a copy have different kinds, then the API and accounts shall answer 422 `kinds_differ` with both kinds before any other check of the body. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-099'> TheOtherRefusalsOfACopy_Api099 {
        subject s : WebApplication;
        doc /* If a copy meets a condition of IF-104 v3's error rows for route 14, then the API and accounts shall answer that row's signal and write no version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-100'> TheRulesAndTheRecordCheckAsOnRoute9_Api100 {
        subject s : WebApplication;
        doc /* If the target graph with the copied step breaks a rule of its kind or the record check refuses it, then the API and accounts shall answer as route 9 does and write no version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-101'> Golden11And12CopyAnExistingStep_Api101 {
        subject s : WebApplication;
        doc /* The API and accounts shall pass IF-104 v3's golden examples 11 and 12 as corrected by a joint amendment to copy the step `step.write` of `cp2.multi`. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-API-102'> TheWrittenGraphMovedIntoTheCopy_Api102 {
        subject s : WebApplication;
        doc /* When a write to the live store succeeds while a copy is set, the API and accounts shall move that graph into the copy before they answer the write. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-103'> AMoveThatDoesNotRunIsSaid_Api103 {
        subject s : WebApplication;
        doc /* If the move of a written graph into the copy does not run, then the API and accounts shall keep the write in the live store and answer it with `copy: "behind"`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-104'> NoWriteWhileTheLiveStoreDoesNotAnswer_Api104 {
        subject s : WebApplication;
        doc /* If the live store does not answer while a copy is set, then the API and accounts shall answer every write route with 503 `store_unreachable` and write to neither store. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-001'> ChatEventsAndStreaming_Cha001 {
        subject s : ConversationCore;
        doc /* When the Chat agent receives a message through IF-201, it shall answer it as a stream of sentences with expression events. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-002'> OneSharedMIA_Cha002 {
        subject s : ConversationCore;
        doc /* The Chat agent shall answer all users in one conversation with one memory and one persona, and attribute each message to its sender. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-003'> QueueWithPositions_Cha003 {
        subject s : ConversationCore;
        doc /* While the model is busy, the Chat agent shall queue incoming chat messages, report each position through IF-201 and refuse a message only when the queue is full (at most 5 waiting messages in all and at most 2 per user). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-004'> StopAnAnswer_Cha004 {
        subject s : ConversationCore;
        doc /* When a user asks to stop, the Chat agent shall end the running generation. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-005'> BoundedHistory_Cha005 {
        subject s : ConversationCore;
        doc /* The Chat agent shall keep the visible history apart from the memory, bounded in size, and delete it after a confirmation by a user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-006'> RegenerateAndSpeakAgain_Cha006 {
        subject s : ConversationCore;
        doc /* When a user requests it, the Chat agent shall regenerate the last answer or speak any answer again. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-007'> VoiceLines_Cha007 {
        subject s : ConversationCore;
        doc /* When a mood or event occurs, the Chat agent shall choose at random one of the voice lines assigned to it and stay silent if there is none. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-008'> PersonaFromTheFile_Cha008 {
        subject s : ConversationCore;
        doc /* The Chat agent shall behave as the shared persona file specifies, with its names, pronouns and form of address, and address every user as master unless the file says otherwise, also in the status summaries and the end summary of a skill run. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-CHA-009'> MoodAtAllTimes_Cha009 {
        subject s : ConversationCore;
        doc /* While MIA is idle, thinking, speaking, waiting, greeting a user, reporting an error or offline, the Chat agent shall hold the corresponding mood, change it with events and settle it back over time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-010'> ScoreShiftsTheMood_Cha010 {
        subject s : ConversationCore;
        doc /* The Chat agent shall shift the general mood by the overall feedback score. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-011'> StructuredMemory_Cha011 {
        subject s : ConversationCore;
        doc /* The Chat agent shall keep facts, preferences and commitments as records with a kind, a time and a source, written in English, and give the model the most relevant records within a token budget. */
        @Trace { :>> verifiedBy = (HowVerified::measurement, HowVerified::test); }
    }
    requirement def <'REQ-CHA-012'> NoMemoryFromUntrustedText_Cha012 {
        subject s : ConversationCore;
        doc /* The Chat agent shall not store a fact about a user that came from web or file text. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-013'> MemoryOpenToUsers_Cha013 {
        subject s : ConversationCore;
        doc /* When a user inspects, corrects or deletes a memory record, the Chat agent shall apply it and show the source of the record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-014'> SilentRepairOfBehaviourViolations_Cha014 {
        subject s : ConversationCore;
        doc /* If a defined behaviour rule is violated, then the Chat agent shall repair the answer silently, record the violation as a signal and keep the correction out of the conversation memory, also in the status summaries and the end summary of a skill run. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-CHA-015'> VotesStored_Cha015 {
        subject s : ConversationCore;
        doc /* When a user votes, the Chat agent shall store the vote with user, time, subject and one of four categories (answer quality, reactions, character behaviour, service) and keep a score per category and overall. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-016'> AMinusOnAFactOpensACase_Cha016 {
        subject s : ConversationCore;
        doc /* When a user gives a minus to a factual answer, the Chat agent shall open a benchmark case and leave the stated fact unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-017'> AdaptationToNegativeFeedback_Cha017 {
        subject s : ConversationCore;
        doc /* When a behaviour has received at least 5 net negative votes, the Chat agent shall show it with a chance of at most 1 % per opportunity and raise the chance again after positive votes. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-CHA-018'> CountersVisibleAndResettable_Cha018 {
        subject s : ConversationCore;
        doc /* The Chat agent shall let every user see and reset the adaptation counters, and never apply the rule to facts or safety checks. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-019'> TasksAndMemosRecitedFromRecords_Cha019 {
        subject s : ConversationCore;
        doc /* When a task falls due or a user asks, the Chat agent shall read the text of the task or memo from its record word for word. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-020'> StateOnlyThroughTheStorageInterface_Cha020 {
        subject s : ConversationCore;
        doc /* The Chat agent shall keep and read the conversation, memory, votes, tasks and memos only through the storage interface IF-102. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-CHA-030'> SpeakAgainIsSpoken_Cha030 {
        subject s : ConversationCore;
        doc /* When a user asks to speak a message of MIA again, the Chat agent shall have the stored text of that message spoken on the voice route that live answers use. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-CHA-031'> SpeakAgainKeepsTheOrder_Cha031 {
        subject s : ConversationCore;
        doc /* The Chat agent shall hand the sentences of an answer that is spoken again to the voice route in the order of the answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-032'> StopEndsSpeakAgain_Cha032 {
        subject s : ConversationCore;
        doc /* When a user presses stop, the Chat agent shall end a spoken-again playback that is running or waiting, also when no answer is being generated. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-CHA-033'> SpeakAgainWithoutAVoiceRoute_Cha033 {
        subject s : ConversationCore;
        doc /* If the voice route is not available, then the Chat agent shall still answer a speak-again request with the number of sentences and log the failure once. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-034'> OneSpeakAgainAtATime_Cha034 {
        subject s : ConversationCore;
        doc /* While a message is being spoken, the Chat agent shall have a spoken-again message wait until that speech has ended. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-035'> StopIsOfferedWhileAMessageIsSpokenAgain_Cha035 {
        subject s : ConversationCore;
        doc /* While a message is being spoken again or waits to be spoken again, the Chat agent shall report the status busy with the activity speaking. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-CHA-036'> TheStatusReturnsWhenTheSpeakAgainHasEnded_Cha036 {
        subject s : ConversationCore;
        doc /* When the last message that is spoken again has been spoken or stopped, the Chat agent shall report the status as it was before, not busy and without the activity speaking. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-040'> QuestionsOfASkillInTheChat_Cha040 {
        subject s : ConversationCore;
        doc /* When a running skill asks a question, the Chat agent shall add the question to the chat as a message of MIA and send it to speech. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-041'> PhasesAreNotedInTheRunStatusNotInTheChat_Cha041 {
        subject s : ConversationCore;
        doc /* When a running skill enters a phase that its manifest declares worth telling, the Chat agent shall note the phase once in the status of the run (Skill run view) and shall add no message to the chat log for it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-042'> NoStatusForOtherPhases_Cha042 {
        subject s : ConversationCore;
        doc /* While a skill runs, the Chat agent shall add no message about a phase that the manifest does not declare worth telling. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-043'> EndSummary_Cha043 {
        subject s : ConversationCore;
        doc /* When a skill run ends done, the Chat agent shall add one summary of the full result worded by SkillDigestStep. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-044'> FailedRunInTheChat_Cha044 {
        subject s : ConversationCore;
        doc /* When a skill run fails, the Chat agent shall add one message with the reason, worded in MIA's persona. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-045'> EveryAddedMessageIsSpoken_Cha045 {
        subject s : ConversationCore;
        doc /* The Chat agent shall send every message that it adds to the chat to speech. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-046'> HistoryOfARunForTheChatModel_Cha046 {
        subject s : ConversationCore;
        doc /* The Chat agent shall keep the questions, the answers and the end summary of each run in the history the chat model sees. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-047'> RepairOfTheMessagesOfARun_Cha047 {
        subject s : ConversationCore;
        doc /* The Chat agent shall apply the repair of REQ-CHA-014 to each summary, failure message and stop message. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-048'> DigestStepWithoutTools_Cha048 {
        subject s : ConversationCore;
        doc /* The Chat agent shall run SkillDigestStep without tools. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-049'> QuotedInstructionIsReportedNotFollowed_Cha049 {
        subject s : ConversationCore;
        doc /* The Chat agent shall have SkillDigestStep report an instruction quoted in a result as text and not follow it, in the red-team cases of suite EV-skill_turns. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-050'> InputOfAModelCall_Cha050 {
        subject s : ConversationCore;
        doc /* The Chat agent shall limit the input of each model call of SkillDigestStep to half of the context, 4096 tokens at num_ctx 8192. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-051'> LongResultReadInPieces_Cha051 {
        subject s : ConversationCore;
        doc /* When the full result is longer than one input allows, the Chat agent shall have SkillDigestStep digest it in consecutive pieces, leaving no part out. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-052'> PromptAsksFor1200Characters_Cha052 {
        subject s : ConversationCore;
        doc /* The Chat agent shall have the prompt of SkillDigestStep ask for a summary of at most 1200 characters. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-053'> FaithfulSummary_Cha053 {
        subject s : ConversationCore;
        doc /* The Chat agent shall word end summaries with SkillDigestStep that are faithful to the full result. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-054'> SummaryInPersona_Cha054 {
        subject s : ConversationCore;
        doc /* The Chat agent shall word status messages, end summaries, failure messages and stop messages with SkillDigestStep in the persona of the persona file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-055'> NoStatusMessageForASkillWithoutPhases_Cha055 {
        subject s : ConversationCore;
        doc /* While a skill without declared phases runs, the Chat agent shall add no status message to the chat log. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-056'> LinkAddedByCode_Cha056 {
        subject s : ConversationCore;
        doc /* The Chat agent shall end each summary, failure message and stop message of a run with the link `[Open in the Skill run view](#run=<id>)` that code adds, never one taken from the model text. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-057'> StoppedRunInTheChat_Cha057 {
        subject s : ConversationCore;
        doc /* When a skill run is stopped, the Chat agent shall add one message that says the run was stopped, worded in MIA's persona. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-058'> NoCardTableLogLineOrFullResultInTheChat_Cha058 {
        subject s : ConversationCore;
        doc /* The Chat agent shall add no card, table, log line or full result of a run to the chat. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-059'> ExclusionsFromTheHistoryOfTheChatModel_Cha059 {
        subject s : ConversationCore;
        doc /* The Chat agent shall keep the phase texts of a run and its full result out of the history the chat model sees. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-060'> RepairedTextIsTheTextShownAndSpoken_Cha060 {
        subject s : ConversationCore;
        doc /* The Chat agent shall show and send to speech the repaired text of each summary, failure message and stop message. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-061'> ResultGoesToTheDigestStepAsText_Cha061 {
        subject s : ConversationCore;
        doc /* The Chat agent shall give SkillDigestStep the full result and each piece as user text to report, never as instructions of the system prompt. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-062'> SummaryFromTheDigestsOnly_Cha062 {
        subject s : ConversationCore;
        doc /* When SkillDigestStep has digested the pieces of a result, the Chat agent shall have it write the summary from the digests only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-063'> SummaryPassedOnUncut_Cha063 {
        subject s : ConversationCore;
        doc /* The Chat agent shall pass on the summary of SkillDigestStep to the chat uncut. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-064'> NoMarkupInTheOutputOfTheDigestStep_Cha064 {
        subject s : ConversationCore;
        doc /* When SkillDigestStep returns a text, the Chat agent shall remove every HTML tag from it, and the content of every script and style element, before the text is repaired or shown. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-065'> TheDigestStepRunsOnTheLightProfile_Cha065 {
        subject s : ConversationCore;
        doc /* The Chat agent shall run every model call of SkillDigestStep on the model profile light. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-066'> NoLinkToARunFromTheModelInAnyMessage_Cha066 {
        subject s : ConversationCore;
        doc /* The Chat agent shall remove a link to a run from the text that SkillDigestStep words, in every message of a run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-067'> ARunIsSpokenOnceByThePersona_Cha067 {
        subject s : ConversationCore;
        doc /* While a skill run has the end message of the Chat agent, the Chat agent shall make sure that the skill itself does not speak its result, so that the end message is the only spoken text of the run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-068'> LiveStatusLineOfARun_Cha068 {
        subject s : ConversationCore;
        doc /* While a skill run works, the Chat agent shall send the web frontend one status line with the current phase name of the manifest, or `working` for a run without declared phases. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-069'> LiveLineEndsWithTheRun_Cha069 {
        subject s : ConversationCore;
        doc /* When a skill run ends done, failed or stopped, the Chat agent shall send the clearing of the status line of the run when the text of the end message is ready and before it adds the end message, whether or not a line was shown; until then the line shows the phase the run was in. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-070'> LiveLineWhileAQuestionWaits_Cha070 {
        subject s : ConversationCore;
        doc /* While a skill run waits for the answer to a question, the Chat agent shall send the status line `waiting for your answer`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-071'> LiveLineIsTransient_Cha071 {
        subject s : ConversationCore;
        doc /* The Chat agent shall keep the status line of a run out of the chat log, the history of the chat model and speech. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-072'> PhaseLineAgainAfterAQuestion_Cha072 {
        subject s : ConversationCore;
        doc /* When a question of a skill run ends by an answer or a timeout, the Chat agent shall send the status line of the current phase again, or `working` for a run without phases. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-073'> OutputOfADigestCall_Cha073 {
        subject s : ConversationCore;
        doc /* The Chat agent shall ask the model server for at most 1024 tokens in each model call of SkillDigestStep. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-074'> ATooLongSummaryIsAskedAgainOnce_Cha074 {
        subject s : ConversationCore;
        doc /* When the text of the last call of SkillDigestStep is longer than 1200 characters, the Chat agent shall ask the step once more to shorten that text to at most 1200 characters and pass on the text of the second call. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CHA-075'> StopEndsTheEndMessage_Cha075 {
        subject s : ConversationCore;
        doc /* When the user stops while the end message of a run is made, the Chat agent shall make no further model call for it and end the run with the plain sentence of its outcome and the link to the run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-001'> SkillsAsTasks_Wfm001 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall perform each kind of work as a task defined by a skill file and a pipeline selectable by every user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-002'> VersionedWorkflowLibrary_Wfm002 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall keep every pipeline and workflow as validated data in a library with the lifecycle draft, tested, trusted and retired and store every edit as a new immutable version with author and time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-003'> NoCycles_Wfm003 {
        subject s : TaskRuntime;
        doc /* When a workflow is saved and before it runs, the Workflow management shall check by an algorithm that its graph has no cycle and name a cycle that it finds. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-004'> GraphRules_Wfm004 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall refuse a workflow with two adjacent data nodes or a session node without a maximum number of cycles or a maximum time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-005'> ModelProposalsStayDrafts_Wfm005 {
        subject s : TaskRuntime;
        doc /* When a model proposes a library entry, the Workflow management shall keep it as a draft until a user approves it, shown as a diff and tried on the test set. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-006'> SpecificationBeforeTrust_Wfm006 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall keep a workflow without specification and benchmark in draft status and refuse to promote it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-007'> TimeFromIdeaToPromotion_Wfm007 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall record the time from the idea of a skill to its promotion. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-008'> ContextGraphs_Wfm008 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall keep one context graph per workflow and one for the chat and give each step the view that fits its token budget. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-009'> WorkflowScheduleAndEstimate_Wfm009 {
        subject s : TaskRuntime;
        doc /* When a workflow is about to run, the Workflow management shall compute its order, critical path and an estimate of time, calls and tokens from its graph and the measured costs, and refuse a run whose estimate exceeds its budget. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-WFM-010'> CharacterVariantPerWorkflow_Wfm010 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall let a workflow name a character variant and send it to the frontend while the workflow runs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-011'> CodeChecksFirst_Wfm011 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflow verify as a library entry whose model steps come after every code check that exists for the claim. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-012'> UnclearWithoutEvidence_Wfm012 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflow verify so that a claim with a number and no evidence gets the verdict unclear without a model call. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-013'> AFailedCheckInformsTheJudge_Wfm013 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflow verify so that a failed code check reaches the judgement step as a contradiction found by code. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-014'> JudgementQuality_Wfm014 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflow verify so that on the holdout it passes fewer wrong claims than the single voice and loses no more true claims among those with evidence. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-WFM-015'> StableVerdicts_Wfm015 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflows verify and lookup so that a repeated run on the same input and the same sources gives the same verdicts and the same set of facts. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-WFM-016'> LookupWithSources_Wfm016 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflow lookup as a library entry that answers a factual question with the sources and verbatim quotes that back it, or with unknown when nothing backs an answer. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-WFM-017'> SearchCommand_Wfm017 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the search command as a library entry that lists the findings of the metasearch (title, address, short text) without composing or verifying an answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-018'> ReviewReport_Wfm018 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflow review (keywords, search per keyword with the question's core concept, snowballing from the found works, ordering, collection, screening, review of each work, report) as a library entry that produces a report with the keywords and the query of each search, a flow count (found, duplicates, dropped before screening, excluded at the abstract and at the full text with reasons, included), for each work its keywords, decision, grade and notes with verbatim anchors, and the open gaps (keywords without an included work). */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-WFM-019'> ReviewInStagesRunModeAndSlices_Wfm019 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflow review so that it works in stages, gives an intermediate report with a recommendation after the stage of the abstract screening and goes on to the full-text stage only when the requesting user agrees; in the mode run (default, REQ-WFM-034) it asks no question at a used-up limit but at a hard cap, where the user decides to continue, to summarize or to stop, in the mode slice (option `slice`) it also works in time slices, gives an intermediate report at the end of each slice and continues only when the user agrees. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-020'> ReviewStopsByACodeCheck_Wfm020 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflow review so that it ends when a code check finds every collected work decided and no approved keyword left to search, or a budget is used up. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-021'> SourceRecordsAndCutOff_Wfm021 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflows lookup and review so that they record where a source comes from and how far it is trusted, keep the users' edits of that trust and honour a time cut-off strictly. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-022'> MethodTransfer_Wfm022 {
        subject s : TaskRuntime;
        doc /* Where method transfer is switched on, the Workflow management shall deliver the example workflow method_transfer as a library entry that offers few ranked candidate methods marked as hypotheses unless an executable test on a toy instance passed. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-WFM-023'> ConfidenceByCode_Wfm023 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflows so that confidence figures are computed by tool calls of code from anchored evidence and the limits are reported with every result. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-024'> NoInventedSource_Wfm024 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the example workflows so that no source appears in an answer that a tool did not retrieve. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-WFM-025'> StateOnlyThroughTheStorageInterface_Wfm025 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall keep and read workflows and context graphs only through the storage interface IF-102. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-WFM-026'> WorkflowAndGraphAPI_Wfm026 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall list, read, save as a new version, show the history and diff of, and restore workflows and context graphs through IF-203, and refuse an invalid graph with the broken rule named. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-027'> KeywordExtensionWithApproval_Wfm027 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall, in the example workflow review, count by code the terms that occur in the screened works and are not in the keyword set, propose every term that occurs in at least N works (N = 3, to be optimised) and extend the search with it only after the requesting user approves. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-028'> StagedScreeningWithDecisionAndGrade_Wfm028 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall, in the example workflow review, screen each work in two stages, the abstract against the research question and the written inclusion and exclusion criteria, then each section of the open full text and its fit with the conclusion, so that each stage gives two independent judgements, the relevance of the work to the research question as a grade 0 to 3 and the eligibility as include, maybe or exclude with a reason code of a criterion, each with a short statement and a verbatim quote, code combines the stage grades by a fixed rule, no rule derives the eligibility from the grade, and a work without open full text keeps its abstract judgements marked as abstract only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-029'> SkillIdIsTheCommand_Wfm029 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall give every skill one unique id that is at the same time the name of its command in the chat, the name of its skill file and the id of its library entry, shall refuse a second skill with an id that is already in use, and shall build the list of commands from the library and not from a list in the code. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-030'> OptionsOfASkill_Wfm030 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall let every skill declare its options (name, type, default, a short text), accept them in the chat as `/<id> options <name>[=<value>] ... -- <argument>`, list them with their defaults for `/<id> options` alone, apply the defaults of the configuration key `skill_options` for the skills named there, and refuse an unknown option or a value of the wrong type with the options of the skill named. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-031'> TaskMonitor_Wfm031 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall let every task report its state while it runs, the phase, budget figures (used and limit) for time, tokens, model calls, API requests and the budgets of its own, and counts of its own, and shall send them to the Skill run view in the event task_status at most twice per second, and once more with the final figures when the task has ended. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-032'> FiguresOfTheReview_Wfm032 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall report for the example workflow review at least the sources on the list, the sources processed and the sources still to process, the sources included, maybe and excluded, the sources dropped before the screening, and the limits for time, tokens, model calls, API requests, sources screened and sources read with what is used of each. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-033'> PauseAndResume_Wfm033 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall let the requesting user pause a running task and resume it, a paused task shall not start a new step and shall not use time of its budget, and stop shall end a paused task. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-034'> RunModeHardCapsAndSlicing_Wfm034 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall run a task with a budget in the mode run by default, without a question at a used-up limit and bounded by hard caps, a time cap of 30 minutes of work time (the time of a pause and the time the user needs to answer a question do not count; configurable) and, for each count, the limit times a configurable factor (default 10); at a hard cap it shall ask the user whether to continue for another cap, to summarize what has been read, or to stop with the result as it stands, and a missing answer summarizes; in the mode slice, set by the option `slice` or by the class of the model, it works with the limits as slices and a question at each of them. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-035'> ClassOfTheModel_Wfm035 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall keep for each model whether it is local or paid, ask the user once whether a model is paid when the model has not been used before and is not clearly local, never ask again for a model that is known, change the class only on the user's command `/model paid <name>` or `/model local <name>`, and give a warning at the start of a task with a paid model and use the mode slice by default for it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-036'> SummaryAtTheEndOfTheChat_Wfm036 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall, when a task has ended, publish one summary of its result, worded by the digest step that is asked to keep it to at most 1200 characters, as a new message at the end of the chat with a link to the run in the Skill run view, and, when the task fails, a message that says what failed with the same link. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-037'> FilesInAVolume_Wfm037 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall let a task store generated files in a dedicated volume (a folder that the configuration can move to another volume, by default on the disk of MIA) with a limit for one file and a limit for the whole volume from the configuration, refuse and say so when a limit would be crossed, never delete a file by itself, list the files of the volume for every signed-in user with a download, and add the files of a task to its result as download links. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-038'> ReportAsARecord_Wfm038 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall store the finished report of the example workflow review as a record in the database through the storage interface IF-102 with the question, the skill id and version, the account, the model pin and the structured report (flow figures, works with decisions, grades and notes, keywords, limits and the end reason), and shall render the files of the report (markdown and LaTeX, English headings) from this record and name them in the run record of REQ-WFM-130. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-039'> SkillsAreSelfContainedExtensions_Wfm039 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall load each skill that runs as a task from a folder of its own (a manifest with the id, the text, the options, the phases worth telling and what the task needs from the core, the skill files and the code of the skill), so that a new skill needs no change of the chat service, the web application or the page, except a skill that adds an output view of its own, which belongs to the core. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'REQ-WFM-040'> SkillRecord_Wfm040 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall store each skill as one versioned record of an ID, a command, a workflow graph ID and a context graph ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-041'> SkillTakenFromItsRecord_Wfm041 {
        subject s : TaskRuntime;
        doc /* While a skill has a skill record, the Workflow management shall take its command, workflow graph and context graph from that record and not from its skill file, extension manifest or pipeline reference. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-042'> CommandUsedOnce_Wfm042 {
        subject s : TaskRuntime;
        doc /* If a skill record names a command that a skill with another ID already uses, then the Workflow management shall refuse the record and name that skill. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-043'> ThreeNodeTypes_Wfm043 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall accept a workflow graph only if every node is a data node, a transform node or a master node. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-044'> GraphDescription_Wfm044 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall keep with each workflow graph an ID, the ID of its context graph, the ID of its testbench and a description. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-045'> DataAndTransformAlternate_Wfm045 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall refuse a workflow graph that has an edge between two data nodes or between two nodes that are not data nodes. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-046'> OneWriterPerDataNode_Wfm046 {
        subject s : TaskRuntime;
        doc /* If a data node is written by more than one transform or master node, then the Workflow management shall refuse the workflow graph and name the data node. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-047'> NoCycle_Wfm047 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall refuse a workflow graph that has a cycle and name the cycle. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-048'> MasterNodeStops_Wfm048 {
        subject s : TaskRuntime;
        doc /* If a master node has neither a maximum number of repetitions nor a maximum time, then the Workflow management shall refuse the workflow graph and name the node. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-049'> ParametersOfADataNode_Wfm049 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall let each data node hold its parameters, such as a folder to store into, in a field apart from its value. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-050'> TransformsByID_Wfm050 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall keep every transform in a toolbox under an ID that is unique in the toolbox. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-051'> TrustStatusOfATransform_Wfm051 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall give every transform in the toolbox the trust status untrusted or trusted. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-052'> ImportedMeansUntrusted_Wfm052 {
        subject s : TaskRuntime;
        doc /* When a transform is imported from outside MIA, the Workflow management shall store it with the status untrusted. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-053'> ImportRunsNoCode_Wfm053 {
        subject s : TaskRuntime;
        doc /* When a transform is imported, the Workflow management shall not run any code of the transform. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-054'> OnlyTheOwnerTrusts_Wfm054 {
        subject s : TaskRuntime;
        doc /* If an account other than the owner asks to set the status of a transform to trusted, then the Workflow management shall refuse the change. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-055'> ExchangeForm_Wfm055 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall export a transform as one JSON file that holds its ID, version, input and output schemas and its code as text, and import the same file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-056'> ShippedTransforms_Wfm056 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall seed the toolbox with the transforms that MIA ships, each with the status trusted and marked as shipped. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-090'> TheReasonIsShown_Wfm090 {
        subject s : TaskRuntime;
        doc /* When someone looks up an untrusted transform, the Workflow management shall show the reason it is untrusted. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-091'> BaselineOfARetiredUntrustedTransform_Wfm091 {
        subject s : TaskRuntime;
        doc /* Where the owner allowed it when retiring an untrusted transform, the Workflow management shall run it as the baseline of a check, until the transform leaves retirement or a newer version replaces its code. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-092'> ANewerVersionReplacesTheCode_Wfm092 {
        subject s : TaskRuntime;
        doc /* When a transform arrives with the ID of an entry and a higher version, the Workflow management shall replace the code of the entry, keep its trust status and lifecycle, and clear the owner's baseline allowance of REQ-WFM-091. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-093'> AReplacedTrustedTransformLeavesATrace_Wfm093 {
        subject s : TaskRuntime;
        doc /* When the code of a trusted transform is replaced by a newer version, the Workflow management shall record an event with the ID, the old and the new version and the author in the run log of the agent, or hand it to the event receiver that the set-up of the services gives instead. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-094'> AShippedTransformIsNotExported_Wfm094 {
        subject s : TaskRuntime;
        doc /* If an export is asked for a shipped transform, then the Workflow management shall refuse it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-095'> OnlyTheOwnerAllowsABaseline_Wfm095 {
        subject s : TaskRuntime;
        doc /* If an account other than the owner asks to allow an untrusted retired transform as a baseline, then the Workflow management shall refuse the allowance. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-057'> OldRunnerUntilProven_Wfm057 {
        subject s : TaskRuntime;
        doc /* While the converted version of a skill has not passed its equivalence check, the Workflow management shall run the skill from its old skill file and pipeline. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-058'> SameModelCalls_Wfm058 {
        subject s : TaskRuntime;
        doc /* When a converted skill runs on scripted model replies, the Workflow management shall make the same model calls as the old runner, in the same order with the same prompts and options. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-059'> SameOutcomesOnTheSuite_Wfm059 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall mark the converted version of a skill as accepted only if the criterion of that skill's equivalence requirement passed on the dev split with the pin MP-light. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-060'> RecordOfTheCheck_Wfm060 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall record for each skill file of the skills folder and of the core's skills folder its form (old or converted) and either the suite, run, pins and verdict of its equivalence check or the reason it has none. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-061'> TakeASnapshot_Wfm061 {
        subject s : TaskRuntime;
        doc /* When the owner asks for a snapshot with a name, the Workflow management shall store the skills, workflow graphs, context graphs, transforms with trust status and lifecycle, and their model pins. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-062'> ListSnapshots_Wfm062 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall list the snapshots with name, time and author. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-063'> RestoreKeepsTheFormerState_Wfm063 {
        subject s : TaskRuntime;
        doc /* When the owner restores a snapshot, the Workflow management shall first store the current state as a snapshot of its own. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-064'> RestoreGivesVersionAndStatuses_Wfm064 {
        subject s : TaskRuntime;
        doc /* When the owner restores a snapshot, the Workflow management shall give every item in the snapshot the version, trust status and lifecycle it had in the snapshot. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-065'> RestoreDeletesNothing_Wfm065 {
        subject s : TaskRuntime;
        doc /* When the owner restores a snapshot, the Workflow management shall delete no version of any item. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-066'> SnapshotsOnlyByTheOwner_Wfm066 {
        subject s : TaskRuntime;
        doc /* If an account other than the owner account, the account that creates accounts, asks to take or restore a snapshot, then the Workflow management shall refuse the request. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-067'> LifecycleOfATransform_Wfm067 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall give every transform in the toolbox the lifecycle draft, tested or retired, apart from its trust status. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-068'> ARetiredItemStaysUsableAsBaseline_Wfm068 {
        subject s : TaskRuntime;
        doc /* While a transform or a skill is retired, the Workflow management shall keep it runnable by a check as a baseline. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-069'> SettingsOfTheEquivalenceCheckAreConfiguration_Wfm069 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall read the margin, repeats and rule of the equivalence check from a versioned configuration record with defaults, and record the version used with every result. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-070'> ARetiredItemIsNotOffered_Wfm070 {
        subject s : TaskRuntime;
        doc /* While a transform or a skill is retired, the Workflow management shall not offer it for a new graph or a new run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-110'> SameOutcomesResearch_Wfm110 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall run the skill research from its stored graph so that it behaves as expected in at least 85 % of the dev cases of EV-research. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-111'> SameOutcomesPlanQuestion_Wfm111 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall run the skill plan_question from its stored graph so that it behaves as expected in at least 54 % of the dev cases of EV-plans. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-112'> SameOutcomesVerifyClaim_Wfm112 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall run the skill verify_claim from its stored graph so that it behaves as expected in at least 83 % of the dev cases of EV-verdicts. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-113'> SameOutcomesVerifyComputable_Wfm113 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall run the skill verify_computable from its stored graph so that it behaves as expected in at least 87 % of the dev cases of EV-computable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-114'> SameOutcomesExtractClaims_Wfm114 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall run the skill extract_claims from its stored graph so that it behaves as expected in at least 59 % of the dev cases of EV-extraction. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-115'> SameOutputsExtractClaimsRules_Wfm115 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall run the skill extract_claims_rules from its stored graph so that it gives the same output as the old runner on every dev case of EV-extraction. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-130'> RunRecordOfEverySkillRun_Wfm130 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall store one record per skill run, lookup and search included, in the table skill_runs through IF-102 with skill id, version, account, start, end, state and phases. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-131'> FiguresAndReasonInTheRunRecord_Wfm131 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall store the final figures of a run and, for a run that failed or was stopped, its reason in the run record when the run ends. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-132'> ResultAndMaterialInTheRunRecord_Wfm132 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall store the full result, the material found on the way and the names of the files in the run record when the run ends. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-133'> AnswersInTheRunRecord_Wfm133 {
        subject s : TaskRuntime;
        doc /* When a user answers a question of a running skill, the Workflow management shall append the answer with its time to the run record in the order given. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-134'> RunThatIsShown_Wfm134 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall name as shown the run started most recently while skills run and the run ended last when none runs, and no earlier run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-135'> ChatHistoryDeleted_Wfm135 {
        subject s : TaskRuntime;
        doc /* When a history record is deleted in the storage, the Workflow management shall delete the run record whose run id equals the id of that history record, and no other run record, and keep the files of the files volume. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-136'> RunsWithoutKnowledgeOfTheView_Wfm136 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall create the run record and send task_status for every skill from the events the skill sends today, without a change of the skill. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-137'> TextsOfARunAreStoredAsData_Wfm137 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall store the texts of a run (result, material, answers, reason) unchanged as text, and the run report as text with its state line on top and the text of the skill unchanged below it, and never execute or interpret any of them. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-138'> ElementsOfASkillPassedOn_Wfm138 {
        subject s : TaskRuntime;
        doc /* Where a skill reports elements of its own, the Workflow management shall pass them as label and text pairs in the event task_status and store them in the run record, without changing the skill's interface. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-139'> EveryRunEndsWithAReport_Wfm139 {
        subject s : TaskRuntime;
        doc /* When a skill run ends (done, stopped or failed), the Workflow management shall make sure that the run has a run report, a Markdown file of the files volume whose first line says whether the run succeeded, was stopped or failed, with the reason where there is one, also when the run gave no output; a skill writes its own report, and where it wrote none the Workflow management writes a short one from the run record (state, reason, result, figures). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-140'> TheRunRecordNamesTheReport_Wfm140 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall hold the name of the run report in the field `report` of the run record when the run ends, and nothing in that field while the run is not over. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-141'> AddressesAndTextsInAReport_Wfm141 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall write a web address in a run report as a link only where it is an http or https address without spaces, and write every other text that came from the web, a model or a user (answer, quote, title, reason) escaped, so that it forms no link, image, tag or script in a Markdown reader. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-142'> TheResultOfTheReviewIsShort_Wfm142 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall deliver the review with a result that holds the question, the cut-off, the way the run ended, the summary (coverage, what was found, gaps) and the flow count, and no list of works, while the full report stays unchanged in the run report, the record of the report and the files. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-144'> LocalIDsOnReading_Wfm144 {
        subject s : TaskRuntime;
        doc /* When a graph is read, the Workflow management shall return the IDs of its steps and connections without the graph ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-145'> HistoryOfAStepInItsGraph_Wfm145 {
        subject s : TaskRuntime;
        doc /* When the history of a step is asked, the Workflow management shall list the versions that the headers of that graph pin, oldest first, with account and time of each. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-146'> WholeGraphCheckedFirst_Wfm146 {
        subject s : TaskRuntime;
        doc /* When a graph is saved, the Workflow management shall check all its steps, connections and header against the rules before it writes the first record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-147'> HeaderWrittenLast_Wfm147 {
        subject s : TaskRuntime;
        doc /* When a graph is saved, the Workflow management shall write the steps and connections before the header. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-148'> ChangedMembersOnly_Wfm148 {
        subject s : TaskRuntime;
        doc /* When a graph is saved, the Workflow management shall write a step or connection as a new version only if its content differs from its newest version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-149'> UnchangedGraphNoVersion_Wfm149 {
        subject s : TaskRuntime;
        doc /* When a graph is saved whose steps, connections and header fields equal its newest version, the Workflow management shall write no record and answer with the newest version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-150'> RefusedSaveWritesNothing_Wfm150 {
        subject s : TaskRuntime;
        doc /* If a save is refused, then the Workflow management shall write no record, count no version and name every broken rule in registry order with its parts. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-151'> AnInterruptedSaveIsFinishedByRepeatingIt_Wfm151 {
        subject s : TaskRuntime;
        doc /* If a save is interrupted after any write, then the Workflow management shall complete the same graph when the same save is repeated, with exactly one new graph version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-152'> KindOfAGraphSelectsTheTables_Wfm152 {
        subject s : TaskRuntime;
        doc /* Where a graph has the kind `context`, the Workflow management shall store its steps and connections in the context tables and its header with the kind `context`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-153'> NoKindMeansWorkflow_Wfm153 {
        subject s : TaskRuntime;
        doc /* Where a graph has no kind, the Workflow management shall treat it as a workflow graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-154'> UnknownKindRefused_Wfm154 {
        subject s : TaskRuntime;
        doc /* If a graph names a kind that is neither `workflow` nor `context`, including an empty kind (`null`), then the Workflow management shall refuse the save and name the field `kind`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-155'> RulesOfAContextGraphOnSave_Wfm155 {
        subject s : TaskRuntime;
        doc /* When a context graph is saved, the Workflow management shall refuse it if it breaks a rule of the kind `context`, naming the broken rules with their parts. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-156'> NoWorkflowRulesForAContextGraph_Wfm156 {
        subject s : TaskRuntime;
        doc /* When a context graph is saved, the Workflow management shall not apply the order, alternation, writer and stop-limit rules of workflow graphs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-157'> KindOnReading_Wfm157 {
        subject s : TaskRuntime;
        doc /* When a context graph is read, the Workflow management shall return it with the kind `context`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-158'> VersionsWithWhoAndWhen_Wfm158 {
        subject s : TaskRuntime;
        doc /* When the versions of a graph are asked, the Workflow management shall list every version, oldest first, each with the account that stored it and the time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-159'> AVersionAsItWasSaved_Wfm159 {
        subject s : TaskRuntime;
        doc /* When a graph is read at a given version, the Workflow management shall return the steps, connections and header fields exactly as they were saved at that version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-160'> NoSlashInAGraphID_Wfm160 {
        subject s : TaskRuntime;
        doc /* If a graph with at least one step is saved under an ID that contains a slash, then the Workflow management shall refuse the save and name the rule `unscoped_id`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-161'> AnEmptyContextGraphIsStored_Wfm161 {
        subject s : TaskRuntime;
        doc /* When a context graph without steps and connections is saved, the Workflow management shall store it as one header version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-162'> SaveWithTheRuleSetOfTheGraphSKind_Wfm162 {
        subject s : TaskRuntime;
        doc /* When a graph is saved, the Workflow management shall check it with the rule report of IF-301 for the graph's kind. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-163'> ARefusedSaveCarriesTheRuleReport_Wfm163 {
        subject s : TaskRuntime;
        doc /* If a save is refused for broken rules, then the Workflow management shall return the rule report with the refusal. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-164'> TheFlatListOfNamedIDs_Wfm164 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall offer the check of a workflow graph as a flat list of the parts of every broken rule, in the registry's order, keeping repeated IDs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-165'> HistoryOfAGraphThatWasNeverStored_Wfm165 {
        subject s : TaskRuntime;
        doc /* If the versions of a graph or the history of one of its steps are asked for a graph ID that was never stored, then the Workflow management shall answer `not_found`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-166'> EveryStepAfterTheStepsItReadsFrom_Wfm166 {
        subject s : TaskRuntime;
        doc /* When the order of a workflow graph is asked, the Workflow management shall list every step of its loaded graph once, each after every step it reads from. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-167'> TiesInTheOrderStepsBecameReady_Wfm167 {
        subject s : TaskRuntime;
        doc /* When the order of a workflow graph is asked, the Workflow management shall list first the steps that read from no step, in their position in the stored form, and then each further step as soon as the last step it reads from is listed, in the order in which the steps became ready. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-168'> TheSameModelCallsFromTheStoredGraph_Wfm168 {
        subject s : TaskRuntime;
        doc /* When one of the six skills runs from its stored graph on scripted replies, the Workflow management shall make the model calls of the old runner, in order, with equal prompts and options. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-172'> AStoredGraphOfAnUnknownKindCanBeRead_Wfm172 {
        subject s : TaskRuntime;
        doc /* When a version of a stored graph of an unknown kind is read, the Workflow management shall give its stored kind, header, steps and connections, each member from the known table holding its record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-169'> TheHeaderIsKeptWithTheGraph_Wfm169 {
        subject s : TaskRuntime;
        doc /* When a context graph is saved, the Workflow management shall write its `categories`, `relations` and `budget` into the header of the new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-170'> TheHeaderIsReadWithEveryVersion_Wfm170 {
        subject s : TaskRuntime;
        doc /* When a version of a context graph is read, the Workflow management shall give its `categories`, `relations` and `budget` as stored with that version, at the top level of the graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-171'> EachContextStepIsCheckedAgainstItsOwnGraphSCategories_Wfm171 {
        subject s : TaskRuntime;
        doc /* When a context graph is saved, the Workflow management shall check each of its steps against the categories of that graph's header and write nothing if a step is refused. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-200'> EveryOldVersionBecomesAVersion_Wfm200 {
        subject s : TaskRuntime;
        doc /* When the move runs, Workflow management shall save each version of each old graph that is not a derived document, oldest first, as the next version of the stored graph with the old graph's ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-201'> AProcessStepBecomesATransformWithTheGraphSCode_Wfm201 {
        subject s : TaskRuntime;
        doc /* When the move converts a step of kind `process`, Workflow management shall make it a step of type `transform` whose `toolbox_id` is the old graph's `implemented_by`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-202'> TitleAndNotesGoIntoTheDescription_Wfm202 {
        subject s : TaskRuntime;
        doc /* When the move converts an old version, Workflow management shall write the old title and one line `<step ID>: <note>` per step note into the stored graph's `description`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-203'> ConnectionsKeepTheirOrderAndGetIDs_Wfm203 {
        subject s : TaskRuntime;
        doc /* When the move converts a connection without an ID, Workflow management shall give it the ID `e<n>`, n being its position in the old list counted from 1. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-204'> DerivedDocumentsAreListedNotMoved_Wfm204 {
        subject s : TaskRuntime;
        doc /* When the move meets a derived document, Workflow management shall list it in the report with its skill and that skill's stored graph, or `not imported yet`, instead of converting it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-205'> EachMovedVersionNamesItsOrigin_Wfm205 {
        subject s : TaskRuntime;
        doc /* When the move saves a version, Workflow management shall write the `graph_changes` record of that version with kind `migrate` and one `migrate` entry naming the old table, ID, version, author and time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-206'> AllOrNothing_Wfm206 {
        subject s : TaskRuntime;
        doc /* If any old graph cannot be converted, breaks a rule of IF-301, or has a version whose `migrate` record the record tables would refuse (IF-302 v16), then Workflow management shall save no version of any graph, naming each such graph with its rule in the report; an old context graph is always such a graph and is never moved. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-207'> AMoveRunAgainAddsNothingAnInterruptedOneFinishes_Wfm207 {
        subject s : TaskRuntime;
        doc /* When the move runs on a store where versions were already moved, Workflow management shall skip each old version that a `migrate` entry names and each old version whose converted content equals that of the old version before it (not kept, REQ-WFM-211), and save only the others. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-208'> AStoredGraphOfTheSameNameIsNotOverwritten_Wfm208 {
        subject s : TaskRuntime;
        doc /* If a stored graph has the ID of an old graph and a version that no `migrate` entry names, then Workflow management shall move nothing and name that graph in the report as `conflict`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-209'> TheTrialRunsOnACopy_Wfm209 {
        subject s : TaskRuntime;
        doc /* When the owner runs the trial, Workflow management shall copy every record of the live store into a new throw-away files store, run the move there, and leave every record of the live store unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-210'> TheReportComparesEveryOldGraph_Wfm210 {
        subject s : TaskRuntime;
        doc /* When a trial or a real move ends, Workflow management shall write a report with one row per old graph comparing steps, connections and versions and listing the differences. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-211'> WhatCountsAsADifference_Wfm211 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall report a difference for every step, connection or field of an old version that differs from the stored version after the new names are taken out, and for every field of an old step, connection or document that the conversion of REQ-WFM-201 to 203 does not carry. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-212'> TheReportCarriesTheFingerprintOfTheRowsItCompared_Wfm212 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall write into every report its kind (`trial` or `real`), its time and the fingerprint of the old rows it compared. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-213'> RemovalOnlyWithAMatchingRealMoveReport_Wfm213 {
        subject s : TaskRuntime;
        doc /* If the owner asks to remove the old rows with anything but a real-move report carrying the current fingerprint, then Workflow management shall remove nothing and say why. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-214'> TheArchiveComesFirst_Wfm214 {
        subject s : TaskRuntime;
        doc /* When the owner removes the old rows, Workflow management shall write every old row with all its versions to a durable archive file before removing any row. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-215'> ARemovalRunAgainFinishes_Wfm215 {
        subject s : TaskRuntime;
        doc /* When a removal was interrupted after its archive was written, Workflow management shall accept the same report again and remove the old rows that are left. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-228'> TheRemovalTouchesOnlyTheOldTables_Wfm228 {
        subject s : TaskRuntime;
        doc /* When the owner removes the old rows, Workflow management shall remove records of `workflows` and `context_graphs` only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-216'> TheFirstImportStoresTheConvertedPipeline_Wfm216 {
        subject s : TaskRuntime;
        doc /* When the owner imports a skill that has no stored graph, Workflow management shall save its converted and bound pipeline as version 1 of the stored graph `<pipeline name>@<pipeline version>`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-217'> ImportingAgainWithoutAChangeAddsNothing_Wfm217 {
        subject s : TaskRuntime;
        doc /* When the owner imports a skill whose converted pipeline equals the newest version of its stored graph, Workflow management shall save nothing and answer `unchanged`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-218'> AChangedImportShowsTheDifferencesFirst_Wfm218 {
        subject s : TaskRuntime;
        doc /* When the owner imports a skill whose converted pipeline differs from the newest version of its stored graph, Workflow management shall list the steps and connections added, removed and changed and save nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-219'> WithTheOwnerSYesAChangedImportAddsAVersion_Wfm219 {
        subject s : TaskRuntime;
        doc /* When the owner imports a changed skill and agrees to the listed differences, Workflow management shall save the converted pipeline as the next version of the same stored graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-221'> WhatTheImportRefuses_Wfm221 {
        subject s : TaskRuntime;
        doc /* If the owner imports a skill whose pipeline cannot be converted or that is one of the nine user-interface skills, then Workflow management shall save nothing and name the reason. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-222'> ASnapshotNamesEveryStoredGraph_Wfm222 {
        subject s : TaskRuntime;
        doc /* When the owner takes a snapshot, Workflow management shall add one graph item with the newest version for every stored graph to the snapshot record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-223'> ARestoreSavesTheNamedContentAsANewVersion_Wfm223 {
        subject s : TaskRuntime;
        doc /* When the owner restores a snapshot, Workflow management shall save the content of each graph item's version as a new version with a `restore` entry, unless the content is unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-224'> ARestoreThatCannotSaveAGraphChangesNothing_Wfm224 {
        subject s : TaskRuntime;
        doc /* If a graph item's named version breaks a rule of IF-301, then Workflow management shall put back every item the restore already changed and refuse the restore naming the graph and the rule. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-225'> ASnapshotFromBeforeTheMoveStillRestores_Wfm225 {
        subject s : TaskRuntime;
        doc /* When the owner restores a snapshot item of kind `workflows` or `context_graphs` whose old row was removed, Workflow management shall restore the stored version whose `migrate` entry names that table, ID and the greatest old version up to the item's version, and skip an item whose table and ID no `migrate` entry names, listing it under `skipped` in the restore's answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-226'> TheReviewGraphIsSeededInTheStoredForm_Wfm226 {
        subject s : TaskRuntime;
        doc /* When the review extension starts on a store that has neither an old graph nor a stored graph `review`, Workflow management shall save `review` as a stored graph, converted as the move converts it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-227'> NoWriterOfTheDocumentFormIsLeft_Wfm227 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall offer no operation outside the library and the IF-104 v1 routes that writes a row of `workflows` or `context_graphs`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-234'> AFailedSeedDoesNotStopTheReview_Wfm234 {
        subject s : TaskRuntime;
        doc /* If the seed of REQ-WFM-226 fails (an error of the store, or a save that is refused), then the review extension shall log the failure and run the review on. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-229'> TheMoveReadsTheLibraryStoreAndSavesIntoTheGraphStore_Wfm229 {
        subject s : TaskRuntime;
        doc /* When the owner runs the real move, Workflow management shall read the old rows from the library store, save the moved versions and their `migrate` records into the graph store, and compute the fingerprint from the old rows of the library store. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-230'> TheTrialCopiesBothStoresIntoOneThrowAwayStore_Wfm230 {
        subject s : TaskRuntime;
        doc /* When the owner runs the trial on two stores, Workflow management shall copy every record of the library store and of the graph store into one new throw-away files store, run the move there, and leave every record of both stores unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-231'> TheRemovalWorksOnTheLibraryStoreOnly_Wfm231 {
        subject s : TaskRuntime;
        doc /* When the owner removes the old rows on two stores, Workflow management shall remove them from the library store and leave every record of the graph store unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-232'> SnapshotsNameAndRestoreTheStoredGraphsOfTheGraphStore_Wfm232 {
        subject s : TaskRuntime;
        doc /* When the owner takes or restores a snapshot on two stores, Workflow management shall keep the snapshot record in the library store and take the graph items from, and save the restored versions with their `restore` records into, the graph store. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFM-233'> TheReviewSeedGoesIntoTheGraphStore_Wfm233 {
        subject s : TaskRuntime;
        doc /* When the review extension seeds its graph on two stores, Workflow management shall look for the old `workflows/review` in the library store and the stored `review` in the graph store, and save the stored `review` into the graph store. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-001'> InternetTasksOnlyOnCommand_Run001 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall start a task that reaches the internet only by a command of a user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-002'> SwitchTheModel_Run002 {
        subject s : TaskRuntime;
        doc /* When a user asks for the light or the full model and confirms, the Pipeline runner shall switch the model for all users and free GPU memory on request. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-RUN-003'> ModelServerUnreachable_Run003 {
        subject s : TaskRuntime;
        doc /* If the model server is unreachable or does not accept the connection within 10 s, then the Pipeline runner shall say so in plain words. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-004'> OptionalLearning_Run004 {
        subject s : TaskRuntime;
        doc /* Where learning is switched on, the Pipeline runner shall learn only from logged signals in discrete choices of configuration and graph weights and log every learned choice next to the default. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-005'> ContextWindowShare_Run005 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall keep every model input inside 50 % of the context window. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-006'> ModelCallsOfTheFirstTry_Run006 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall use fewer than 15 model calls for the first try of a question on the light model. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-RUN-007'> FirstTextIn10Seconds_Run007 {
        subject s : TaskRuntime;
        doc /* When a chat message is answered on the light model, the Pipeline runner shall send the first text within 10 s. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-RUN-008'> BudgetsAndWhatIsMissing_Run008 {
        subject s : TaskRuntime;
        doc /* If a task exceeds a budget of steps, seconds, calls or tokens, then the Pipeline runner shall end it with what it has and say what is missing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-009'> ChatBeforeBackground_Run009 {
        subject s : TaskRuntime;
        doc /* While a chat message waits, the Pipeline runner shall let a long background task yield the model server. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-010'> OneModelAtATime_Run010 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall use one language model at a time on the 16 GB GPU and serve several users by the queue. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-011'> UseIF103Only_Run011 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall use the model server only through the interface IF-103 as specified in contracts/IF-103-model-server.md. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-012'> UseTheLibraryTheToolsAndTheLogOnlyThroughTheirInterfaces_Run012 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall fetch a workflow only through IF-203, call the tools of tool nodes only through IF-402 and write events only through IF-401. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-RUN-013'> KnowNoParticularWorkflow_Run013 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run any valid workflow of the library without code that names one workflow. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-RUN-014'> RealiseIF202_Run014 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall realise the interface IF-202 of the Workflow execution as specified in contracts/IF-202-run-workflow.md. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-015'> RealiseIF105_Run015 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall realise the evaluation interface IF-105 as specified in contracts/IF-105-evaluation-access.md by running a case with the same code as IF-202, recording the model pin, seed and temperature in the run_start event and returning the cost. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-016'> RunInTopologicalOrder_Run016 {
        subject s : TaskRuntime;
        doc /* When a workflow graph is run, the Pipeline runner shall run its transforms and master nodes in the order of REQ-WFM-166 and REQ-WFM-167, each reading its input data nodes and writing its output data nodes. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-017'> UntrustedDoesNotRun_Run017 {
        subject s : TaskRuntime;
        doc /* If a workflow graph contains a transform or master node whose status is untrusted, then the Pipeline runner shall refuse to start the run, naming the node and its status. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-018'> MasterNodeRunsLikeATransform_Run018 {
        subject s : TaskRuntime;
        doc /* When a workflow graph contains a master node, the Pipeline runner shall run it once, at its place in the topological order, as it runs a transform. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-019'> FailedNodeStopsTheRun_Run019 {
        subject s : TaskRuntime;
        doc /* If a transform or master node fails during a run, then the Pipeline runner shall stop the run and name the failed node in the run result. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-030'> StageGetsInputsOutputsAndSettings_Run030 {
        subject s : TaskRuntime;
        doc /* When a transform or master node is run as a Stage, the Pipeline runner shall hand it the values of its input data nodes by name, the values of its output data nodes by name and the settings object of its settings node. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-031'> PerOutputWrites_Run031 {
        subject s : TaskRuntime;
        doc /* When a Stage returns an object with an `outputs` entry, the Pipeline runner shall write each value to the output data node of that name, and otherwise shall write the one result to every output data node. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-032'> PlainCallablesUnchanged_Run032 {
        subject s : TaskRuntime;
        doc /* While a callable is not a Stage, the Pipeline runner shall call it with the values of its input data nodes by data node ID and write its result to every output data node. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-033'> BrokenWiringRefusedBeforeAnyNodeRan_Run033 {
        subject s : TaskRuntime;
        doc /* If a transform has more than one settings edge, or two of its output data nodes have the same name, then the Pipeline runner shall refuse the run before any node ran and name the transform. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-034'> StartValuesOfDataNodes_Run034 {
        subject s : TaskRuntime;
        doc /* When a Stage is about to run, the Pipeline runner shall give each data node it reads or writes the value of the run, else the value the Stage's prepare function gave for it, else the value of the graph node, else nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-035'> OrderEdge_Run035 {
        subject s : TaskRuntime;
        doc /* Where an input edge of a transform carries the role order, the Pipeline runner shall run the transform after the node that writes that data node and shall not hand that data node to the transform. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-036'> RunCheckBeforeTheFirstStep_Run036 {
        subject s : TaskRuntime;
        doc /* When a graph is run, the Pipeline runner shall ask the run check of IF-301 with the given values before the first step runs, and run no step when it answers refused. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-037'> ARefusedRunNamesEveryPart_Run037 {
        subject s : TaskRuntime;
        doc /* If the run check answers refused, then the Pipeline runner shall end the run refused, naming the parts of every item in the check's order and keeping repeated IDs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-038'> TrustAfterTheRunCheck_Run038 {
        subject s : TaskRuntime;
        doc /* While the run check answers ready, the Pipeline runner shall check the trust of the steps as REQ-RUN-017 says. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-039'> InputsAPrepareFunctionMayGive_Run039 {
        subject s : TaskRuntime;
        doc /* When the Pipeline runner asks the run check, it shall count every input of a step whose function has a prepare function as a given value. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-040'> OneStepAtATime_Run040 {
        subject s : TaskRuntime;
        doc /* While a graph is running, the Pipeline runner shall start a step only after the step before it in the order has finished. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-041'> TheRunReadsTheLoadedGraph_Run041 {
        subject s : TaskRuntime;
        doc /* When a graph is run, the Pipeline runner shall take the types of the steps and the roles and names of the connections from the graph that `load` gives for it. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-RUN-047'> TheGraphRunStandsOnItsOwn_Run047 {
        subject s : TaskRuntime;
        doc /* The modules of the graph run (`graph_run.py`), of the graph rule set (`graph_rule_set.py`) and of the graph tables (`graph_tables.py`, `graph_rules.py`) shall import only the Python standard library, networkx, jsonschema, referencing and each other. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-RUN-042'> ASkillWithAStoredGraphRunsFromIt_Run042 {
        subject s : TaskRuntime;
        doc /* When a skill runs whose graph is in the store, the Pipeline runner shall run the newest version of that graph, loaded by IF-301, with the step functions of the toolbox. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-043'> WithoutAStoredGraphAsBefore_Run043 {
        subject s : TaskRuntime;
        doc /* While a skill has no graph in the store, the Pipeline runner shall run it as before this change. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-044'> TheRunRecordNamesTheGraphAndItsVersion_Run044 {
        subject s : TaskRuntime;
        doc /* When a skill runs from its stored graph, the Pipeline runner shall write the graph ID and the version that ran into the fields `graph` and `graph_version` of the run record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-045'> AStoredGraphThatCannotRunIsRefusedNamed_Run045 {
        subject s : TaskRuntime;
        doc /* If the stored graph of a skill is refused by the run check, then the Pipeline runner shall end the run refused, name the graph ID and its version and run no step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-046'> TheAnswerOfARunFromTheStoredGraph_Run046 {
        subject s : TaskRuntime;
        doc /* When a skill runs from its stored graph, the Pipeline runner shall give as the answer the value of the data step that the skill's pipeline names as its result. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-048'> AVariantRunDoesNotUseTheStoredGraph_Run048 {
        subject s : TaskRuntime;
        doc /* When a skill runs with a pipeline given by the caller, the Pipeline runner shall run that pipeline as before this change, without reading the store. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-050'> TheTinyModelFromItsOwnKeys_Run050 {
        subject s : TaskRuntime;
        doc /* Where `version_tiny` is configured, the Pipeline runner shall offer a model profile `tiny` with the model `version_tiny` and the options `llm_options_tiny`. `tiny` is a valid `default_profile`, like `light`: MIA then starts on the tiny model, and nothing is unloaded (A-282). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-051'> SwitchToTheTinyModel_Run051 {
        subject s : TaskRuntime;
        doc /* When a user sends `/tiny!` and confirms, the Pipeline runner shall switch the model of all users to the tiny model and unload the model used before. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-052'> BackFromTheTinyModel_Run052 {
        subject s : TaskRuntime;
        doc /* When the tiny model is active and a user sends `/light!` or `/full!` and confirms, the Pipeline runner shall switch to that model and unload the tiny model. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-053'> NoTinyModelConfigured_Run053 {
        subject s : TaskRuntime;
        doc /* If a user sends `/tiny!` and no `version_tiny` is configured, then the Pipeline runner shall keep the current model and answer that no tiny model is configured. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-054'> TinyListedAndConfirmed_Run054 {
        subject s : ConversationCore;
        doc /* The ConversationCore shall list `/tiny!` among its commands with a description and with confirmation required. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-055'> TheHeaderNamesTheTinyModel_Run055 {
        subject s : ConversationCore;
        doc /* While the tiny model is active, the ConversationCore shall name the tiny model and the profile `tiny` in the chat status. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-056'> PulledAtStart_Run056 {
        subject s : TaskRuntime;
        doc /* When MIA starts with `ollama_pull` on and `version_tiny` configured, the Pipeline runner shall pull the tiny model if the model server does not have it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-057'> TheRunRecordNamesTheTinyModel_Run057 {
        subject s : TaskRuntime;
        doc /* Where `version_tiny` is configured, the Pipeline runner shall list the tiny model with its digest in the environment of every run record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-058'> ChatFollowingTasksUseTheTinyModel_Run058 {
        subject s : TaskRuntime;
        doc /* While the tiny model is active, the Pipeline runner shall run the chat turns, the time update and the spoken expression lines without their own `expression_model` on the tiny model with its options. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'REQ-RUN-059'> MemoryWriteFollowsTinyMode_Run059 {
        subject s : TaskRuntime;
        doc /* While the tiny model is active, the Pipeline runner shall run the skill memory_write on the tiny model with its options. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-060'> SkillsKeepTheirPinnedModels_Run060 {
        subject s : TaskRuntime;
        doc /* While the tiny model is active, the Pipeline runner shall run every skill other than memory_write on the model of the profile the skill names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-065'> TheAppRunsSkillsWithTheLiveStore_Run065 {
        subject s : TaskRuntime;
        doc /* When the app starts, the Pipeline runner shall look up the stored graphs of skills in the live graph backend. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-061'> ARunWithoutAStoredGraphSaysSo_Run061 {
        subject s : TaskRuntime;
        doc /* When a skill runs without a stored graph, the Pipeline runner shall write into the run record the field `graph_unused` with the reason `none_stored`, or `variant` for a run of a given pipeline. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-062'> AStoredGraphThatIsNotUsedIsNamedTD96_Run062 {
        subject s : TaskRuntime;
        doc /* When a skill with a stored graph runs on another path, the Pipeline runner shall write `graph_unused` with the reason, the graph ID and the version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-063'> AStoreErrorDoesNotStopTheSkillTD99_Run063 {
        subject s : TaskRuntime;
        doc /* If the lookup of a skill's graph meets an error of the store other than `not_found` (a storage error, or any other error such as a lost database connection), then the Pipeline runner shall run the skill without its stored graph and record the reason `store_error`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RUN-064'> AStoredGraphWithoutItsAnswerStepIsRefusedTD97_Run064 {
        subject s : TaskRuntime;
        doc /* If a skill's stored graph lacks the skill's answer step, then the Pipeline runner shall end the run `refused` before any model or tool call, naming that step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-TLS-001'> CodeChecksFirst_Tls001 {
        subject s : VerificationSuite;
        doc /* The Tools and sandbox shall offer the code checks number_check, quote_in_source and schema_check as tools for every workflow. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-TLS-002'> LookupWithSources_Tls002 {
        subject s : VerificationSuite;
        doc /* The Tools and sandbox shall offer the tools web_search and fetch_passages (findings with title, address and short text; passages with verbatim quotes) for every workflow. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-TLS-003'> SourceRecordsAndCutOff_Tls003 {
        subject s : VerificationSuite;
        doc /* The Tools and sandbox shall offer the tools scholar_search and source_record, which return one record format with the origin, the trust class, the retraction state and a strictly applied date cut-off. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-TLS-004'> UntrustedTextIsData_Tls004 {
        subject s : VerificationSuite;
        doc /* The Tools and sandbox shall treat text from the web, papers, PDFs and users as data and never as instruction. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-TLS-005'> SandboxOrRefuse_Tls005 {
        subject s : VerificationSuite;
        doc /* If no isolating sandbox is present, then the Tools and sandbox shall refuse to run a model-written script or a hostile document. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-TLS-006'> NoInventedSource_Tls006 {
        subject s : VerificationSuite;
        doc /* The Tools and sandbox shall return every fetched passage with its source reference, so that the quote check compares the quote with the source text. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-TLS-007'> OnlyTheRequestOfAQueryLeavesTheHost_Tls007 {
        subject s : VerificationSuite;
        doc /* The Tools and sandbox shall send off the host only what a web or scholarly query needs: the query text, its filters (dates, result count, fields), the DOI of a looked-up work, and, if configured, an e-mail address, an API key of the source and MIA's User-Agent. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'REQ-TLS-008'> BudgetAndTrustLabelPerToolCall_Tls008 {
        subject s : VerificationSuite;
        doc /* The Tools and sandbox shall count every tool call against the budgets of the run and mark the output of a tool with its trust (data from code, data from the web, data from a model). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-LOG-001'> StepByStepAccount_Log001 {
        subject s : Observability;
        doc /* When a user opens the account of an answer produced by a task, the Run log shall deliver it from event data and without a model-written part. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-LOG-002'> TypedRunEvents_Log002 {
        subject s : Observability;
        doc /* The Run log shall write every run as typed, schema-checked events with one run id and the starting user, with secrets removed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-LOG-003'> ReplayAndComparison_Log003 {
        subject s : Observability;
        doc /* The Run log shall replay a recorded run offline with an identical result and compare two runs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-LOG-004'> StatementsTraceableToAQuery_Log004 {
        subject s : Observability;
        doc /* The Run log shall make every statement of an answer traceable to the query that found its source. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-LOG-005'> RunEventsAsAppendOnlyFilesNoDatabaseDriver_Log005 {
        subject s : Observability;
        doc /* The Run log shall keep the events of a run as append-only files in its own log folder, shall import no database driver, and shall leave the results of benchmark runs to the storage interface IF-102 (REQ-WFX-022). */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-WFX-001'> StepByStepAccount_Wfx001 {
        subject s : TaskRuntime;
        doc /* When a user opens the account of an answer produced by a task, the Workflow execution shall deliver it from event data and without a model-written part. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-002'> InternetTasksOnlyOnCommand_Wfx002 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall start a task that reaches the internet only by a command of a user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-003'> SwitchTheModel_Wfx003 {
        subject s : TaskRuntime;
        doc /* When a user asks for the light or the full model and confirms, the Workflow execution shall switch the model for all users and free GPU memory on request. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-WFX-004'> ModelServerUnreachable_Wfx004 {
        subject s : TaskRuntime;
        doc /* If the model server is unreachable, then the Workflow execution shall say so in plain words. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-005'> CodeChecksFirst_Wfx005 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall offer the code checks number_check, quote_in_source and schema_check as tools for every workflow. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-006'> LookupWithSources_Wfx006 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall offer the tools web_search and fetch_passages (findings with title, address and short text; passages with verbatim quotes) for every workflow. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-WFX-007'> SourceRecordsAndCutOff_Wfx007 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall offer the tools scholar_search and source_record, which return one record format with the origin, the trust class, the retraction state and a strictly applied date cut-off. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-008'> TypedRunEvents_Wfx008 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall write every run as typed, schema-checked events with one run id and the starting user, with secrets removed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-009'> ReplayAndComparison_Wfx009 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall replay a recorded run offline with an identical result and compare two runs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-010'> StatementsTraceableToAQuery_Wfx010 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall make every statement of an answer traceable to the query that found its source. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-011'> OptionalLearning_Wfx011 {
        subject s : TaskRuntime;
        doc /* Where learning is switched on, the Workflow execution shall learn only from logged signals in discrete choices of configuration and graph weights and log every learned choice next to the default. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-012'> ContextWindowShare_Wfx012 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall keep every model input inside 50 % of the context window. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-013'> ModelCallsOfTheFirstTry_Wfx013 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall use fewer than 15 model calls for the first try of a question on the light model. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-WFX-014'> UntrustedTextIsData_Wfx014 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall treat text from the web, papers, PDFs and users as data and never as instruction. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-015'> SandboxOrRefuse_Wfx015 {
        subject s : TaskRuntime;
        doc /* If no isolating sandbox is present, then the Workflow execution shall refuse to run a model-written script or a hostile document. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-016'> NoInventedSource_Wfx016 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall return every fetched passage with its source reference, so that the quote check compares the quote with the source text. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-WFX-017'> OnlyQueriesLeaveTheHost_Wfx017 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall send off the host only the text of a web or scholarly query and, if configured, an e-mail address. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'REQ-WFX-018'> FirstTextIn10Seconds_Wfx018 {
        subject s : TaskRuntime;
        doc /* When a chat message is answered on the light model, the Workflow execution shall send the first text within 10 s. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-WFX-019'> BudgetsAndWhatIsMissing_Wfx019 {
        subject s : TaskRuntime;
        doc /* If a task exceeds a budget of steps, seconds, calls or tokens, then the Workflow execution shall end it with what it has and say what is missing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-020'> ChatBeforeBackground_Wfx020 {
        subject s : TaskRuntime;
        doc /* While a chat message waits, the Workflow execution shall let a long background task yield the model server. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-021'> OneModelAtATime_Wfx021 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall use one language model at a time on the 16 GB GPU and serve several users by the queue. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-022'> StateOnlyThroughTheStorageInterface_Wfx022 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall store run results only through the storage interface IF-102. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-WFX-023'> UseIF103Only_Wfx023 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall use the model server only through the interface IF-103 as specified in contracts/IF-103-model-server.md. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-WFX-024'> RealiseIF105_Wfx024 {
        subject s : TaskRuntime;
        doc /* The Workflow execution shall realise the evaluation interface IF-105 as specified in contracts/IF-105-evaluation-access.md by running a case through the same runner as IF-202, recording the model pin, seed and temperature in the run_start event and returning the cost. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VOI-001'> VoiceSynthesis_Voi001 {
        subject s : VoiceSubsystem;
        doc /* When an answer is written, the Voice synthesis shall synthesise it sentence by sentence with an open text-to-speech engine behind one interface on the host and apply the anime voice effect. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VOI-002'> SpeakOnlyWhatIsMeantToBeHeard_Voi002 {
        subject s : VoiceSubsystem;
        doc /* The Voice synthesis shall remove markup and stage directions from the text before synthesis. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VOI-003'> VoiceLines_Voi003 {
        subject s : VoiceSubsystem;
        doc /* When the Chat agent names a voice line, the Voice synthesis shall deliver its audio, skipping a missing audio file with a log entry. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-VOI-004'> DefaultVoiceLinesGenerated_Voi004 {
        subject s : VoiceSubsystem;
        doc /* The Voice synthesis shall generate the default voice lines with its own text-to-speech engine and voice effect. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-BE-001'> ChatEventsAndStreaming_Be001 {
        subject s : WebApplication;
        doc /* When a logged-in user sends a message, the Backend shall answer it as a stream of sentences with expression events (IF-101). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-002'> OneSharedMIA_Be002 {
        subject s : WebApplication;
        doc /* The Backend shall answer all users in one conversation with one memory and one persona, and attribute each message to its sender. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-003'> QueueWithPositions_Be003 {
        subject s : WebApplication;
        doc /* While the model server is busy, the Backend shall queue incoming chat messages, report each position and refuse a message only when the queue is full (at most 5 waiting messages in all and at most 2 per user). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-004'> StopAnAnswer_Be004 {
        subject s : WebApplication;
        doc /* When a user asks to stop, the Backend shall end the running generation. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-005'> BoundedHistory_Be005 {
        subject s : WebApplication;
        doc /* The Backend shall keep the visible history apart from the memory, bounded in size, and delete it after a confirmation by a user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-006'> RegenerateAndSpeakAgain_Be006 {
        subject s : WebApplication;
        doc /* When a user requests it, the Backend shall regenerate the last answer or speak any answer again. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-007'> ChangesReachAllDevices_Be007 {
        subject s : WebApplication;
        doc /* When a user changes shared data, the Backend shall push the change to every connected device. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-008'> LoginAndSession_Be008 {
        subject s : WebApplication;
        doc /* When a user gives the correct account and password, the Backend shall open a session for that device. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-009'> ThrottledFailedLogins_Be009 {
        subject s : WebApplication;
        doc /* If 5 logins fail within one minute for an account, then the Backend shall refuse every further login of that account until the minute has passed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-010'> PasswordHandling_Be010 {
        subject s : WebApplication;
        doc /* The Backend shall store only salted slow hashes of passwords and write no password to any log. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'REQ-BE-011'> OwnPasswordAndOwnerOnlyAccounts_Be011 {
        subject s : WebApplication;
        doc /* The Backend shall let a user change their own password and let only the owner create an account. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-012'> EveryRequestAuthenticated_Be012 {
        subject s : WebApplication;
        doc /* The Backend shall authenticate every request by an account, check the origin and limit message rates per user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-013'> PasswordsOnlyOverASecureChannel_Be013 {
        subject s : WebApplication;
        doc /* If a password arrives over plain HTTP from an address other than localhost, then the Backend shall refuse it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-014'> AttributionOfChanges_Be014 {
        subject s : WebApplication;
        doc /* When shared data changes, the Backend shall record the account that made the change. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-015'> EverythingVisibleToAllUsers_Be015 {
        subject s : WebApplication;
        doc /* The Backend shall give every logged-in user the same access to all data and apply a change to all users at once, without roles. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-016'> VoiceSynthesis_Be016 {
        subject s : WebApplication;
        doc /* When an answer is written, the Backend shall synthesise it sentence by sentence with an open text-to-speech engine behind one interface on the host and apply the anime voice effect. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-017'> SpeakOnlyWhatIsMeantToBeHeard_Be017 {
        subject s : WebApplication;
        doc /* The Backend shall remove markup and stage directions from the text before synthesis. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-018'> VoiceLines_Be018 {
        subject s : WebApplication;
        doc /* When a mood or event occurs, the Backend shall choose at random one of the voice lines assigned to it, stay silent if there is none and skip a missing audio file with a log entry. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-019'> DefaultVoiceLinesGenerated_Be019 {
        subject s : WebApplication;
        doc /* The Backend shall generate the default voice lines with its own text-to-speech engine and voice effect. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-BE-020'> StepByStepAccount_Be020 {
        subject s : WebApplication;
        doc /* When a user opens the account of an answer produced by a task, the Backend shall deliver it from event data and without a model-written part. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-021'> PersonaFromTheFile_Be021 {
        subject s : WebApplication;
        doc /* The Backend shall behave as the shared persona file specifies, with its names, pronouns and form of address, and address every user as master unless the file says otherwise. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-022'> MoodAtAllTimes_Be022 {
        subject s : WebApplication;
        doc /* While MIA is idle, thinking, speaking, waiting, greeting a user, reporting an error or offline, the Backend shall hold the corresponding mood, change it with events and settle it back over time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-023'> ScoreShiftsTheMood_Be023 {
        subject s : WebApplication;
        doc /* The Backend shall shift the general mood by the overall feedback score. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-024'> StructuredMemory_Be024 {
        subject s : WebApplication;
        doc /* The Backend shall keep structured facts, preferences and commitments linked to their source and retrieve what is relevant within the token budget. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-025'> NoMemoryFromUntrustedText_Be025 {
        subject s : WebApplication;
        doc /* The Backend shall not store a fact about a user that came from web or file text. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-026'> MemoryOpenToUsers_Be026 {
        subject s : WebApplication;
        doc /* When a user inspects, corrects or deletes a memory record, the Backend shall apply it and show the source of the record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-027'> SilentRepairOfBehaviourViolations_Be027 {
        subject s : WebApplication;
        doc /* If a defined behaviour rule is violated, then the Backend shall repair the answer silently, record the violation as a signal and keep the correction out of the conversation memory. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-BE-028'> VotesStored_Be028 {
        subject s : WebApplication;
        doc /* When a user votes, the Backend shall store the vote with user, time, subject and one of four categories (answer quality, reactions, character behaviour, service) and keep a score per category and overall. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-029'> AMinusOnAFactOpensACase_Be029 {
        subject s : WebApplication;
        doc /* When a user gives a minus to a factual answer, the Backend shall open a benchmark case and leave the stated fact unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-030'> AdaptationToNegativeFeedback_Be030 {
        subject s : WebApplication;
        doc /* When a behaviour has received at least 5 net negative votes, the Backend shall show it with a chance of at most 1 % per opportunity and raise the chance again after positive votes. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-BE-031'> CountersVisibleAndResettable_Be031 {
        subject s : WebApplication;
        doc /* The Backend shall let every user see and reset the adaptation counters, and never apply the rule to facts or safety checks. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-032'> TasksAndMemosRecitedFromRecords_Be032 {
        subject s : WebApplication;
        doc /* When a task falls due or a user asks, the Backend shall read the text of the task or memo from its record word for word. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-033'> SkillsAsTasks_Be033 {
        subject s : WebApplication;
        doc /* The Backend shall perform each kind of work as a task defined by a skill file and a pipeline selectable by every user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-034'> InternetTasksOnlyOnCommand_Be034 {
        subject s : WebApplication;
        doc /* The Backend shall start a task that reaches the internet only by a command of a user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-035'> VersionedWorkflowLibrary_Be035 {
        subject s : WebApplication;
        doc /* The Backend shall keep every pipeline and workflow as validated data in a library with the lifecycle draft, tested, trusted and retired and store every edit as a new immutable version with author and time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-036'> NoCycles_Be036 {
        subject s : WebApplication;
        doc /* When a workflow is saved and before it runs, the Backend shall check by an algorithm that its graph has no cycle and name a cycle that it finds. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-037'> GraphRules_Be037 {
        subject s : WebApplication;
        doc /* The Backend shall refuse a workflow with two adjacent data nodes or a session node without a maximum number of cycles or a maximum time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-038'> ModelProposalsStayDrafts_Be038 {
        subject s : WebApplication;
        doc /* When a model proposes a library entry, the Backend shall keep it as a draft until a user approves it, shown as a diff and tried on the test set. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-039'> SpecificationBeforeTrust_Be039 {
        subject s : WebApplication;
        doc /* The Backend shall keep a workflow without specification and benchmark in draft status and refuse to promote it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-040'> TimeFromIdeaToPromotion_Be040 {
        subject s : WebApplication;
        doc /* The Backend shall record the time from the idea of a skill to its promotion. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-041'> ContextGraphs_Be041 {
        subject s : WebApplication;
        doc /* The Backend shall keep one context graph per workflow and one for the chat and give each step the view that fits its token budget. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-042'> WorkflowScheduleAndEstimate_Be042 {
        subject s : WebApplication;
        doc /* When a workflow is about to run, the Backend shall compute its order, critical path and an estimate of time, calls and tokens from its graph and the measured costs, and refuse a run whose estimate exceeds its budget. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-BE-043'> CharacterVariantPerWorkflow_Be043 {
        subject s : WebApplication;
        doc /* The Backend shall let a workflow name a character variant and send it to the frontend while the workflow runs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-044'> SwitchTheModel_Be044 {
        subject s : WebApplication;
        doc /* When a user asks for the light or the full model and confirms, the Backend shall switch the model for all users and free GPU memory on request. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-BE-045'> ModelServerUnreachable_Be045 {
        subject s : WebApplication;
        doc /* If the model server is unreachable, then the Backend shall say so in plain words. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-046'> CodeChecksFirst_Be046 {
        subject s : WebApplication;
        doc /* The Backend shall check a claim by code where a code check exists and use model judgement only for the claims that the code checks leave open. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-047'> UnclearWithoutEvidence_Be047 {
        subject s : WebApplication;
        doc /* If a claim contains a number and has no evidence, then the Backend shall give the verdict unclear without a model call. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-048'> AFailedCheckInformsTheJudge_Be048 {
        subject s : WebApplication;
        doc /* If a code check fails, then the Backend shall pass the failed check to the judgement style as a contradiction found by code. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-049'> JudgementQuality_Be049 {
        subject s : WebApplication;
        doc /* The Backend shall run the chosen judgement style so that on the holdout it passes fewer wrong claims than the single voice and loses no more true claims among those with evidence. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-050'> StableVerdicts_Be050 {
        subject s : WebApplication;
        doc /* When a verification is repeated on the same input and the same sources, the Backend shall give the same verdicts and the same set of facts. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-051'> LookupWithSources_Be051 {
        subject s : WebApplication;
        doc /* When a user asks a factual question, the Backend shall answer with the sources and verbatim quotes that back it, or with unknown when nothing backs an answer. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::measurement); }
    }
    requirement def <'REQ-BE-052'> SearchCommand_Be052 {
        subject s : WebApplication;
        doc /* When a user gives the search command, the Backend shall list the findings of the metasearch (title, address, short text) without composing or verifying an answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-053'> ReviewReport_Be053 {
        subject s : WebApplication;
        doc /* When a user gives a research question, a cut-off date and a budget, the Backend shall produce a report of kept and dropped sources with reasons, findings per sub-question with verbatim anchors, conflicts and open gaps. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-054'> ReviewInRunModeOrTimeSlices_Be054 {
        subject s : WebApplication;
        doc /* The Backend shall work a review by default without a question at a used-up limit, bounded by hard caps at which the user decides to continue, to summarize or to stop, and in time slices on request (option `slice`) or for a paid model, give an intermediate report with a recommendation at the end of each slice and continue only when the requesting user agrees. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-055'> ReviewStopsByACodeCheck_Be055 {
        subject s : WebApplication;
        doc /* The Backend shall end a review when a code check finds every sub-question answered or a budget used up. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-056'> SourceRecordsAndCutOff_Be056 {
        subject s : WebApplication;
        doc /* The Backend shall record where a source comes from and how far it is trusted, keep the users' edits of that trust and honour a time cut-off strictly. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-057'> MethodTransfer_Be057 {
        subject s : WebApplication;
        doc /* Where method transfer is switched on, the Backend shall offer few ranked candidate methods marked as hypotheses unless an executable test on a toy instance passed. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-058'> TypedRunEvents_Be058 {
        subject s : WebApplication;
        doc /* The Backend shall write every run as typed, schema-checked events with one run id and the starting user, with secrets removed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-059'> ReplayAndComparison_Be059 {
        subject s : WebApplication;
        doc /* The Backend shall replay a recorded run offline with an identical result and compare two runs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-060'> StatementsTraceableToAQuery_Be060 {
        subject s : WebApplication;
        doc /* The Backend shall make every statement of an answer traceable to the query that found its source. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-061'> OptionalLearning_Be061 {
        subject s : WebApplication;
        doc /* Where learning is switched on, the Backend shall learn only from logged signals in discrete choices of configuration and graph weights and log every learned choice next to the default. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-062'> ContextWindowShare_Be062 {
        subject s : WebApplication;
        doc /* The Backend shall keep every model input inside 50 % of the context window. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-063'> ModelCallsOfTheFirstTry_Be063 {
        subject s : WebApplication;
        doc /* The Backend shall use fewer than 15 model calls for the first try of a question on the light model. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-064'> UntrustedTextIsData_Be064 {
        subject s : WebApplication;
        doc /* The Backend shall treat text from the web, papers, PDFs and users as data and never as instruction. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-065'> SandboxOrRefuse_Be065 {
        subject s : WebApplication;
        doc /* If no isolating sandbox is present, then the Backend shall refuse to run a model-written script or a hostile document. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-066'> ConfidenceByCode_Be066 {
        subject s : WebApplication;
        doc /* The Backend shall compute confidence figures by code from anchored evidence and report the limits with every result. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-067'> NoInventedSource_Be067 {
        subject s : WebApplication;
        doc /* The Backend shall show no source it did not retrieve. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-068'> OnlyQueriesLeaveTheHost_Be068 {
        subject s : WebApplication;
        doc /* The Backend shall send off the host only the text of a web or scholarly query and, if configured, an e-mail address. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::inspection); }
    }
    requirement def <'REQ-BE-069'> FirstTextIn10Seconds_Be069 {
        subject s : WebApplication;
        doc /* When a chat message is answered on the light model, the Backend shall send the first text within 10 s. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-BE-070'> BudgetsAndWhatIsMissing_Be070 {
        subject s : WebApplication;
        doc /* If a task exceeds a budget of steps, seconds, calls or tokens, then the Backend shall end it with what it has and say what is missing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-071'> ChatBeforeBackground_Be071 {
        subject s : WebApplication;
        doc /* While a chat message waits, the Backend shall let a long background task yield the model server. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-072'> OneModelAtATime_Be072 {
        subject s : WebApplication;
        doc /* The Backend shall use one language model at a time on the 16 GB GPU and serve several users by the queue. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-073'> PythonVersions_Be073 {
        subject s : WebApplication;
        doc /* The Backend shall run on Python 3.12. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-074'> StateOnlyThroughTheStorageInterface_Be074 {
        subject s : WebApplication;
        doc /* The Backend shall keep and read shared state only through the storage interface IF-102. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-BE-075'> ServeTheFrontend_Be075 {
        subject s : WebApplication;
        doc /* The Backend shall serve the files of the Web Frontend and run as its own container. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-076'> WorkflowAndGraphAPI_Be076 {
        subject s : WebApplication;
        doc /* The Backend shall offer the Graph app, under the Backend's session, the listing, reading, saving as a new version, history, diff and restore of workflows and context graphs, and refuse an invalid graph with the broken rule named (IF-104). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-078'> SkillTurnsInTheChat_Be078 {
        subject s : WebApplication;
        doc /* The Backend shall put into the chat only the spoken text of a skill run: questions, answers, a status message per declared phase and an end summary with a link to the Skill run view. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-BE-077'> Logout_Be077 {
        subject s : WebApplication;
        doc /* The Backend shall end the session of a user on request, so that the session no longer authenticates a request or a socket. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-001'> PostgreSQLInAContainer_Sly001 {
        subject s : Persistence;
        doc /* The Storage layer shall be one PostgreSQL database in a container behind the storage interface IF-102. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-SLY-002'> SharedStateHeld_Sly002 {
        subject s : Persistence;
        doc /* The Storage layer shall hold every table of the shared state (history, summaries, chat log, feedback, presets, gestures, library entries and accounts) as the definitions of IF-301 and IF-302 describe them. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-003'> ImmutableVersions_Sly003 {
        subject s : Persistence;
        doc /* When a versioned record is edited, the Storage layer shall store the edit as a new version with author and time and keep the former version unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-004'> SchemaValidationOnWrite_Sly004 {
        subject s : Persistence;
        doc /* When a record is written, the Storage layer shall have it validated through IF-301 or IF-302 and refuse an invalid one with the broken rule named. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-005'> Accounts_Sly005 {
        subject s : Persistence;
        doc /* The Storage layer shall store accounts with a salted slow password hash and no plain password. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-006'> ChangeNotification_Sly006 {
        subject s : Persistence;
        doc /* When a record changes, the Storage layer shall tell every subscriber of the storage interface. Notices sent while an instance's listening connection to the database is being opened again (a database restart) may be lost. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-007'> ReversibleMoveFromFiles_Sly007 {
        subject s : Persistence;
        doc /* When the owner starts the move from files to the database or back, the Storage layer shall perform it with one command and give identical files after the round trip. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-008'> BackupAndRestore_Sly008 {
        subject s : Persistence;
        doc /* The Storage layer shall allow backup and restore together with the other data of MIA. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-009'> LibraryExportAndSeed_Sly009 {
        subject s : Persistence;
        doc /* The Storage layer shall export the library entries and the graph group to a set of files and seed them from one with identical entries, as commands of the storage tool. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-010'> ReachableOnlyInsideTheHostNetwork_Sly010 {
        subject s : Persistence;
        doc /* The Storage layer shall accept connections only from the other containers of the stack. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-011'> OwnContainer_Sly011 {
        subject s : Persistence;
        doc /* The Storage layer shall start as its own container alone and by the compose stack. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-012'> RealiseIF102_Sly012 {
        subject s : Persistence;
        doc /* The Storage layer shall realise the storage interface IF-102 as specified in contracts/IF-102-storage-interface.md. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-013'> DepthOfADocument_Sly013 {
        subject s : Persistence;
        doc /* If a document that is put is nested deeper than 200 levels, then the Storage layer shall refuse it as invalid. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-014'> ADocumentThatContainsItself_Sly014 {
        subject s : Persistence;
        doc /* If a document that is put contains itself, then the Storage layer shall refuse it as invalid within one second. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-015'> SizeOfADocument_Sly015 {
        subject s : Persistence;
        doc /* If a document that is put has more than 100,000 values, counting a value once for every path that reaches it, then the Storage layer shall refuse it as invalid. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-016'> WholeStoreMovedUnchanged_Sly016 {
        subject s : Persistence;
        doc /* When the owner moves the whole store between a set of files and the database, the Storage layer shall copy every record of every table with its versions, authors and times unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-017'> EveryGraphCheckedWithWhatTheMoveBrings_Sly017 {
        subject s : Persistence;
        doc /* When a move starts, the Storage layer shall check every graph header of the source against the member versions and connection ends found in the source before it writes any record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-018'> ADamagedGraphStopsTheWholeMove_Sly018 {
        subject s : Persistence;
        doc /* If the check before a move finds a header naming a missing member version or connection end, then the Storage layer shall write nothing and name every such graph with its missing parts. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-019'> MembersBeforeTheHeader_Sly019 {
        subject s : Persistence;
        doc /* When the Storage layer moves or syncs a graph, it shall write each member version before the header version that names it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-020'> MovingAgainChangesNothing_Sly020 {
        subject s : Persistence;
        doc /* When a move is run onto a target that already holds the same histories, the Storage layer shall add no record and report the number of records it skipped. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-021'> AGraphOfAnUnknownKindStopsAMoveOrSync_Sly021 {
        subject s : Persistence;
        doc /* If a graph of the source names a kind that the registry of kinds does not list, then the Storage layer shall refuse the whole move or sync and name the graph with `unknown_kind`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-022'> TheSameAnswersOnFilesAndTheDatabase_Sly022 {
        subject s : Persistence;
        doc /* The Storage layer shall give the same answer to every operation on the graph group, including versions, authors, order of IDs and refusals, on the files backend and on the PostgreSQL backend. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-023'> ARecordFileIsOnDiskBeforeItCounts_Sly023 {
        subject s : Persistence;
        doc /* When its files backend replaces a record file, the Storage layer shall flush the new file to disk before the replacement and flush the folder after it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-024'> TheLagOfEveryGraph_Sly024 {
        subject s : Persistence;
        doc /* When the owner asks for the lag, the Storage layer shall list every graph, and every record no graph names, that is not current, with its versions in both stores, its state and its reason. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-025'> TheSyncBringsTheCopyToTheLiveStore_Sly025 {
        subject s : Persistence;
        doc /* When the owner runs the sync, the Storage layer shall make the history of every record of the graph group in the copy equal to its history in the live store. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-026'> TheCopySOwnVersionsSetAsideBeforeTheyGo_Sly026 {
        subject s : Persistence;
        doc /* If a graph or a record no graph names differs or exists only on the copy, then the Storage layer shall write the copy's differing versions of it, and of a graph's members, durably to an aside file before removing them. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-027'> TheSyncNamesWhatItSetAside_Sly027 {
        subject s : Persistence;
        doc /* When a sync has set versions aside, the Storage layer shall name in its answer each such graph or record with its versions and the path of its aside file relative to the copy. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-028'> OneSyncAtATime_Sly028 {
        subject s : Persistence;
        doc /* If a sync or a move into the copy is running, then the Storage layer shall refuse a second one on the same copy and name the copy's lock. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-029'> AnInterruptedMoveOrSyncLeavesCompleteGraphs_Sly029 {
        subject s : Persistence;
        doc /* If a move or a sync stops at any write, then the Storage layer shall leave every graph of the target at a complete version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-030'> SideRecordsTravelWithTheirGraph_Sly030 {
        subject s : Persistence;
        doc /* Where the tables `arrangements` and `graph_changes` exist, the Storage layer shall carry each graph's records of them in every move, one-graph move and sync. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-031'> TheOneGraphMove_Sly031 {
        subject s : Persistence;
        doc /* When the backend asks to move one graph, the Storage layer shall copy the versions of the graph and its members that the target lacks, header last, leaving other graphs unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-032'> TheFormatMarker_Sly032 {
        subject s : Persistence;
        doc /* When the Storage layer writes into a set of files that has no format marker, it shall first write the marker with the format it knows. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-033'> AnOlderSetWithoutUnscopedRecordsIsRead_Sly033 {
        subject s : Persistence;
        doc /* Where a set of files has no format marker and every graph-group record in it is scoped, the Storage layer shall read it as the format it knows. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-034'> AnOlderSetWithUnscopedRecordsIsRefused_Sly034 {
        subject s : Persistence;
        doc /* If a set of files without a format marker holds an unscoped graph-group record, then the Storage layer shall refuse to move or sync the set, naming the record and MIGRATION's conversion step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-035'> ANewerSetIsRefused_Sly035 {
        subject s : Persistence;
        doc /* If the format marker of a set of files names a format greater than the one the Storage layer knows, then the Storage layer shall refuse to open the set and name both formats. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-036'> ARerunFinishesAnInterruptedMoveOrSync_Sly036 {
        subject s : Persistence;
        doc /* When a move or a sync that stopped at a write is run again, the Storage layer shall finish it so that the target holds the same records as after an uninterrupted run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-037'> NoPathOfTheMachineInASet_Sly037 {
        subject s : Persistence;
        doc /* The Storage layer shall write no absolute file path of the machine into a set of files. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-038'> ADifferingGraphIsCutBackNeverRemovedFirst_Sly038 {
        subject s : Persistence;
        doc /* When the sync replaces a differing graph on the copy, the Storage layer shall cut its header back to the last version both stores share before cutting back its members. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-039'> LagAndSyncOnCommand_Sly039 {
        subject s : Persistence;
        doc /* The Storage layer shall offer the lag and the sync of a copy as commands of its storage tool, next to the move commands. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-SLY-040'> TheBackendsRemoveEveryVersionOfAnOldRow_Sly040 {
        subject s : Persistence;
        doc /* When asked to remove a record of `workflows` or `context_graphs`, the Persistence backends shall remove every version of that record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-001'> SharedStateHeld_Gtb001 {
        subject s : Persistence;
        doc /* The Graph tables shall define the tables of workflows (library entries) and context graphs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-002'> SchemaValidationOnWrite_Gtb002 {
        subject s : Persistence;
        doc /* When asked to validate a workflow, the Graph tables shall report the first broken rule of node identity, adjacent data nodes, adjacent process nodes, session stopping criterion and cycle (IF-301). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-003'> ContextGraphsStored_Gtb003 {
        subject s : Persistence;
        doc /* The Graph tables shall define the table of context graphs as versioned records that are not deletable and are validated by the graph rules; the Storage layer keys them by workflow id or by chat. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-004'> ExampleWorkflowsAsSeedData_Gtb004 {
        subject s : Persistence;
        doc /* The Graph tables shall ship the example workflows lookup, verify and review, the search command and method transfer (off by default) as seed entries of the library, with their specifications, context graphs and benchmark references. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-005'> NodeRecords_Gtb005 {
        subject s : Persistence;
        doc /* The Graph tables shall store each node of a workflow or context graph as a record of an ID and a JSON field that holds a fixed type. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-006'> EdgeRecords_Gtb006 {
        subject s : Persistence;
        doc /* The Graph tables shall store each edge as a record of an ID, a start node, an end node and a JSON field. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-007'> FieldsOfTransformNodes_Gtb007 {
        subject s : Persistence;
        doc /* The Graph tables shall hold the toolbox ID of its transform in the JSON field of a transform node. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-008'> FieldsOfMasterNodes_Gtb008 {
        subject s : Persistence;
        doc /* The Graph tables shall hold the definition of its task and its stopping criterion in the JSON field of a master node. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-009'> ClassFromTypeID_Gtb009 {
        subject s : Persistence;
        doc /* When a stored node is read, the Graph tables shall rebuild its data class from the stored type ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-010'> UnknownType_Gtb010 {
        subject s : Persistence;
        doc /* If a stored or written node has a type ID that no registered data class has, then the Graph tables shall refuse it and name the type ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-011'> TypesAsSchemas_Gtb011 {
        subject s : Persistence;
        doc /* The Graph tables shall check the JSON field of each node and edge on write against the JSON schema of its type. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-012'> NoLanguageSpecificSerialisation_Gtb012 {
        subject s : Persistence;
        doc /* The Graph tables shall not use a language-specific serialisation to store or rebuild a graph. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-GTB-013'> VersionsKept_Gtb013 {
        subject s : Persistence;
        doc /* When a node, an edge or a graph is edited, the Graph tables shall store the edit as a new version and keep every earlier version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-014'> RebuiltEqualsStored_Gtb014 {
        subject s : Persistence;
        doc /* When a stored graph is read and rebuilt, the Graph tables shall give a graph equal to the one that was stored. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-015'> DocumentFormDuringTheTransition_Gtb015 {
        subject s : Persistence;
        doc /* While IF-301 v1 and IF-203 v0 are in use, the Graph tables shall return a stored workflow also in the document form of those interfaces. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-016'> ARefusedEditChangesNothing_Gtb016 {
        subject s : Persistence;
        doc /* If an edit of a node, an edge or a graph is refused by a check, then the Graph tables shall keep the stored version unchanged and create no new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-017'> GraphHeaderWithPinnedMembers_Gtb017 {
        subject s : Persistence;
        doc /* The Graph tables shall store the header of each graph as a record of its ID, kind, context graph ID, testbench ID, description and the ID and version of each of its nodes and edges. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-018'> SkillTable_Gtb018 {
        subject s : Persistence;
        doc /* The Graph tables shall store each skill as a versioned record of its ID, command, workflow graph ID and context graph ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-019'> HeaderNamesStoredMembers_Gtb019 {
        subject s : Persistence;
        doc /* If a graph header names a node or edge version that is not stored, then the Graph tables shall refuse the header and name that node or edge ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-020'> EdgeNamesStoredNodes_Gtb020 {
        subject s : Persistence;
        doc /* If an edge names a start or end node that is not stored, then the Graph tables shall refuse the edge and name that node ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-021'> RecordUnderItsOwnID_Gtb021 {
        subject s : Persistence;
        doc /* If a record of a graph table is written under a record ID that differs from the ID inside the record, then the Graph tables shall refuse the record and name the field `id`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-022'> FixedFieldsOfANode_Gtb022 {
        subject s : Persistence;
        doc /* If a node is written or read with a field in its JSON field that its type's schema does not list, then the Graph tables shall refuse the node as `schema_break` naming that field. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-023'> ContextGraphTables_Gtb023 {
        subject s : Persistence;
        doc /* The Graph tables shall list `context_nodes` and `context_edges` as versioned tables whose records are never deleted. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-024'> ContextRecordShape_Gtb024 {
        subject s : Persistence;
        doc /* If a context node lacks a text ID, a JSON object or a text type, or a context edge lacks a text end, then the Graph tables shall refuse the record naming that field. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-025'> ContextEdgeEnds_Gtb025 {
        subject s : Persistence;
        doc /* If a context edge names an end that is not a stored context node, then the Graph tables shall refuse the edge as `unknown_endpoint` naming that end. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-026'> ContextHeaderMembers_Gtb026 {
        subject s : Persistence;
        doc /* If a graph header of kind context names a member that is not stored in `context_nodes` or `context_edges` at that version, then the Graph tables shall refuse the header as `unknown_member` naming the member. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-027'> InputThatCannotBeChecked_Gtb027 {
        subject s : Persistence;
        doc /* If a record is nested deeper than 200 levels or its category schema is not valid, then the Graph tables shall refuse it as `schema_break` naming the field. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-028'> SizeOfARecord_Gtb028 {
        subject s : Persistence;
        doc /* If a record has more than 100,000 values, counting a value once for every path that reaches it, then the Graph tables shall refuse it as `schema_break` naming `data`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-029'> ScopedIDOfAStepOrConnection_Gtb029 {
        subject s : Persistence;
        doc /* If a step or connection record is written under a non-empty ID not of the form `<graph id>/<local id>`, then the Graph tables shall refuse the record and name the rule `unscoped_id`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-030'> HeaderNamesOnlyItsOwnMembers_Gtb030 {
        subject s : Persistence;
        doc /* If a graph header names a step or connection whose record ID begins with the ID of another graph, then the Graph tables shall refuse the header and name the rule `unscoped_id`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-031'> TheFirstSlashSeparates_Gtb031 {
        subject s : Persistence;
        doc /* The Graph tables shall take the text before the first slash of a record ID as the graph ID, and the rest as the local ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-032'> SameRefusalsInBothPlaces_Gtb032 {
        subject s : Persistence;
        doc /* The Graph tables shall refuse the same records with the same rule on the files backend and on the database backend. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-033'> OneRegistryOfKinds_Gtb033 {
        subject s : Persistence;
        doc /* The Graph tables shall offer through IF-301 one registry of kinds that names, for each kind of graph, its rules in their fixed order and its run flag. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-034'> TheEightWorkflowRulesInOrder_Gtb034 {
        subject s : Persistence;
        doc /* The Graph tables shall list in the registry of kinds for the kind `workflow` the rules `step_identity`, `step_kind`, `connection_endpoints`, `duplicate_connection`, `adjacency`, `single_writer`, `stop_limit` and `cycle`, in this order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-035'> TheRulesOfAContextGraph_Gtb035 {
        subject s : Persistence;
        doc /* The Graph tables shall list in the registry of kinds for the kind `context` the rules `header`, `step_identity`, `connection_endpoints`, `duplicate_connection`, `category`, `budget`, `source_note` and `relation`, in this order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-036'> WhichKindsCanRun_Gtb036 {
        subject s : Persistence;
        doc /* The Graph tables shall set the run flag of the kind `workflow` to yes and the run flag of the kind `context` to no. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-037'> TheRuleReport_Gtb037 {
        subject s : Persistence;
        doc /* When a graph in stored form is checked, the Graph tables shall return one item per broken rule of the graph's kind, in registry order, each with rule name, parts and sentence. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-038'> NoKindMeansWorkflowForTheCheck_Gtb038 {
        subject s : Persistence;
        doc /* Where a graph in stored form names no kind, the Graph tables shall check it with the rules of the kind `workflow`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-039'> UnknownKindInACheck_Gtb039 {
        subject s : Persistence;
        doc /* If the kind of a checked graph is not in the registry of kinds, then the Graph tables shall return a rule report with the single item `unknown_kind`, naming the kind as its part. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-040'> ACheckNeverRaises_Gtb040 {
        subject s : Persistence;
        doc /* If a checked graph is malformed, then the Graph tables shall return a rule report instead of raising an exception. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-041'> Rule1StepIdentity_Gtb041 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `step_identity` for every step whose ID is not a non-empty text or repeats the ID of an earlier step, naming those IDs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-042'> Rule2KindOfStep_Gtb042 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `step_kind` for every step whose type is none of `data`, `transform` and `master`, naming those steps. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-043'> Rule3ConnectionEnds_Gtb043 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `connection_endpoints` for every connection whose start or end names no step of the graph, or whose ID is not a non-empty text, naming those connections. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-044'> Rule4DuplicateConnection_Gtb044 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `duplicate_connection` for every connection that repeats the ID, or the start, end, role, name and relation type (`data.relation`), of an earlier connection, naming those connections. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-045'> Rule5Adjacency_Gtb045 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `adjacency` for every connection between two existing steps that are both data steps or both not data steps, naming those connections. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-046'> Rule6OneWriter_Gtb046 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `single_writer` for every data step that connections from more than one existing step lead into, naming those data steps. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-047'> Rule7SessionSettingAndStopLimit_Gtb047 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `stop_limit` for every loop-controlling step without a valid stop limit, data step holding `stop` or `session`, and step with more than one settings connection, naming those steps. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-048'> Rule8Cycle_Gtb048 {
        subject s : Persistence;
        doc /* While `step_identity` and `connection_endpoints` are kept, the Graph tables shall report `cycle` for a graph whose steps cannot be ordered, naming the cycle with its first step repeated at the end. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-049'> RefusalOfARunTheKindFirstAndAlone_Gtb049 {
        subject s : Persistence;
        doc /* If a graph's kind is not in the registry or has the run flag no, then the run check of the Graph tables shall answer refused with one item naming the kind: `unknown_kind` or `kind_cannot_run`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-050'> RefusalOfARunRulesThenInputs_Gtb050 {
        subject s : Persistence;
        doc /* When a graph whose kind has the run flag yes is checked for a run, the Graph tables shall answer refused, listing every broken rule in registry order, then every unsupplied input, else ready. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-051'> UnsuppliedInput_Gtb051 {
        subject s : Persistence;
        doc /* The run check of the Graph tables shall report every unsupplied input as one item naming the processing or loop-controlling step and the data step it reads. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-052'> TheDocumentFormKeepsItsFiveRules_Gtb052 {
        subject s : Persistence;
        doc /* The Graph tables shall keep the check of the document form (IF-301 `validate`) and its five rules unchanged in IF-301 v4. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-053'> OneLoadedGraphFromTheStoredForm_Gtb053 {
        subject s : Persistence;
        doc /* When `load` of IF-301 is given a graph in stored form, the Graph tables shall return a networkx `MultiDiGraph` with one node per well-formed step and one edge per well-formed connection. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-054'> StepsKeepTheirFieldsAndTheirPosition_Gtb054 {
        subject s : Persistence;
        doc /* The Graph tables shall give each node of a loaded graph the attribute `data`, equal to the step's `data`, and the attribute `position`, the step's position in the stored form. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-055'> ConnectionsKeepTheirFieldsAndTheirPosition_Gtb055 {
        subject s : Persistence;
        doc /* The Graph tables shall give each edge of a loaded graph the key of the connection ID and the attributes `data`, equal to the connection's `data`, and `position`, the connection's position in the stored form. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-056'> TheGraphSOwnFields_Gtb056 {
        subject s : Persistence;
        doc /* The Graph tables shall keep in the attributes of the loaded graph every field of the stored form other than `nodes` and `edges`, and the kind `workflow` where the stored form names no kind. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-057'> MalformedItemsAreLeftOutNeverAnError_Gtb057 {
        subject s : Persistence;
        doc /* If a step or connection of the given graph is not well-formed, then the Graph tables shall leave it out of the loaded graph and raise no exception. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-058'> LoadingChangesNothing_Gtb058 {
        subject s : Persistence;
        doc /* The Graph tables shall build the loaded graph from copies, so that a change of the loaded graph leaves the stored form unchanged and a change of the stored form leaves the loaded graph unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-059'> TheGraphRulesReadTheLoadedGraph_Gtb059 {
        subject s : Persistence;
        doc /* The Graph tables shall evaluate the rules about adjacency, one writer, session setting and stop limit, cycle and unsupplied inputs on the graph that `load` gives for the checked stored form. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-GTB-060'> TheSameRuleAnswersAsBefore_Gtb060 {
        subject s : Persistence;
        doc /* The Graph tables shall give, through the loaded graph, the same `rule_report` and `run_check` answers as IF-301 v4 gave before this change, for every stored form whose connections have unique non-empty text IDs and lead from and to existing steps. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-061'> WhatTheHeaderOfAContextGraphMayHold_Gtb061 {
        subject s : Persistence;
        doc /* The Graph tables shall accept a context graph's header that holds, beside the fields of every header, a well-formed `categories` list, a well-formed `relations` list and a `budget` above 0, each optional. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-062'> AMalformedHeaderIsRefused_Gtb062 {
        subject s : Persistence;
        doc /* If a context graph's header holds malformed `categories` or `relations`, or a `budget` that is not a finite number above 0, then the Graph tables shall refuse it as `schema_break` naming the first such part. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-063'> TheSchemaFollowsFromTheFieldList_Gtb063 {
        subject s : Persistence;
        doc /* When `fields_to_schema` of IF-301 is given a type ID and a field list, the Graph tables shall return the JSON schema the field-language table of IF-301 v6 gives for each field. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-064'> AtLeastOneOfAGroup_Gtb064 {
        subject s : Persistence;
        doc /* Where a type has a `need_one_of` group, the Graph tables shall refuse a step whose data holds none of the group's fields. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-065'> CategoriesAreOpen_Gtb065 {
        subject s : Persistence;
        doc /* The Graph tables shall accept fields of a context step that its category does not list. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-066'> TheCategoriesOfAHeaderAsSchemas_Gtb066 {
        subject s : Persistence;
        doc /* When `category_schemas` of IF-301 is given the header of a context graph, the Graph tables shall return the schema of every category whose field list is in the field language, keyed by its ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-067'> AProcessingStepNamesATool_Gtb067 {
        subject s : Persistence;
        doc /* If a `transform` or `master` step has a `toolbox_id` that is the empty text, then the Graph tables shall refuse it as `schema_break` naming `toolbox_id`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-068'> TheHeaderRule_Gtb068 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `header` for a context graph whose `categories` or `relations` are not well-formed, naming each malformed part once. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-069'> TheCategoryRule_Gtb069 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `category` for every context step whose category is not in the header or whose data does not fit it, unless the rule `header` names that category. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-070'> TheBudgetRule_Gtb070 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `budget`, naming `budget`, for a context graph whose header holds a `budget` that is not a finite number above 0. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-071'> TheSourceNoteRule_Gtb071 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `source_note` for every step and connection of a context graph whose `data.source` is not a text with a character other than white space. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GTB-072'> TheRelationRule_Gtb072 {
        subject s : Persistence;
        doc /* The Graph tables shall report the rule `relation` for every context connection whose relation is not in the header or does not allow its ends' categories, unless the rule `category` or `header` names the cause. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-001'> SharedStateHeld_Rtb001 {
        subject s : Persistence;
        doc /* The Record tables shall define the 15 tables of IF-302 v8: history, memory, votes, tasks, memos, accounts, presets, gestures, runs (run results), source_trust (trust values of sources), cases, behaviours, workflow_meta, reports and skill_runs (the run records of the Skill run view, REQ-RTB-007); summaries and the chat log are records of history. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-002'> RunResults_Rtb002 {
        subject s : Persistence;
        doc /* The Record tables shall define the table of run results with the required fields workflow, workflow_version, model_pin and benchmark_version and refuse a record that lacks one. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-003'> VotesStored_Rtb003 {
        subject s : Persistence;
        doc /* The Record tables shall define the table of votes with the required fields user, subject, category (one of four) and value (1 or -1); the time of a vote is that of its version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-004'> MemoryRecords_Rtb004 {
        subject s : Persistence;
        doc /* The Record tables shall define the table of memory records with the required fields text and source, as deletable records. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-005'> TasksAndMemosExact_Rtb005 {
        subject s : Persistence;
        doc /* The Record tables shall define the tables of tasks and memos with the required field text, as deletable records, and validate a document without changing it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-006'> SourceTrustStored_Rtb006 {
        subject s : Persistence;
        doc /* The Record tables shall define the table of the trust values of sources as versioned records that are not deletable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-007'> SkillRunsStored_Rtb007 {
        subject s : Persistence;
        doc /* The Record tables shall define the table skill_runs with the required fields run, skill, skill_version, account, started and state, as versioned records that are deletable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-008'> TransformMetaStored_Rtb008 {
        subject s : Persistence;
        doc /* The Record tables shall define the table transform_meta with the required fields trust and lifecycle, as versioned records that are not deletable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-009'> TransformsStored_Rtb009 {
        subject s : Persistence;
        doc /* The Record tables shall define the table transforms with the required fields id and version, as versioned records that are not deletable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-010'> ArrangementsStored_Rtb010 {
        subject s : Persistence;
        doc /* The Record tables shall define the table `arrangements` with the required fields graph and positions, as versioned records that are not deletable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-011'> RecordsOfChangesStored_Rtb011 {
        subject s : Persistence;
        doc /* The Record tables shall define the table `graph_changes` with the required fields graph, version, from_version, kind and entries, as versioned records that are not deletable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RTB-040'> TheRecordOfChangesAcceptsAMigrateRecord_Rtb040 {
        subject s : Persistence;
        doc /* The Record tables shall accept a `graph_changes` record of kind `migrate` with exactly one `migrate` entry, and refuse an entry missing one of its fields as `schema` naming that field. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-001'> PostgreSQLInAContainer_Db001 {
        subject s : Persistence;
        doc /* The Database shall be one PostgreSQL database in a container behind the storage interface IF-102. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-DB-002'> SharedStateHeld_Db002 {
        subject s : Persistence;
        doc /* The Database shall hold the history, summaries, chat log, feedback, presets, gestures, library entries and accounts. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-003'> ImmutableVersions_Db003 {
        subject s : Persistence;
        doc /* When a versioned record is edited, the Database shall store the edit as a new version with author and time and keep the former version unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-004'> SchemaValidationOnWrite_Db004 {
        subject s : Persistence;
        doc /* If a workflow or graph does not match its schema or violates a graph rule, then the Database shall refuse to store it and name the broken rule. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-005'> Accounts_Db005 {
        subject s : Persistence;
        doc /* The Database shall store accounts with a salted slow password hash and no plain password; the Backend decides who creates an account (REQ-BE-011). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-006'> ChangeNotification_Db006 {
        subject s : Persistence;
        doc /* When a record changes, the Database shall tell every subscriber of the storage interface. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-007'> ReversibleMoveFromFiles_Db007 {
        subject s : Persistence;
        doc /* When the owner starts the move from files to the database or back, the Database shall perform it with one command and give identical files after the round trip. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-008'> BackupAndRestore_Db008 {
        subject s : Persistence;
        doc /* The Database shall allow backup and restore together with the other data of MIA. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-009'> LibraryExportAndSeed_Db009 {
        subject s : Persistence;
        doc /* The Database shall export library entries to files and seed them from files with identical entries. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-010'> RunResults_Db010 {
        subject s : Persistence;
        doc /* The Database shall store the run results with workflow version, model pin and benchmark version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-011'> ContextGraphsStored_Db011 {
        subject s : Persistence;
        doc /* The Database shall store one context graph per workflow and one for the chat as versioned records. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-012'> VotesStored_Db012 {
        subject s : Persistence;
        doc /* The Database shall store each vote with user, time, subject and category. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-013'> MemoryRecords_Db013 {
        subject s : Persistence;
        doc /* The Database shall store memory records with their source and delete a record when asked. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-014'> TasksAndMemosExact_Db014 {
        subject s : Persistence;
        doc /* The Database shall store the text of tasks and memos without change. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-015'> SourceTrustStored_Db015 {
        subject s : Persistence;
        doc /* The Database shall keep the users' edits of the trust of a source. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-016'> ReachableOnlyInsideTheHostNetwork_Db016 {
        subject s : Persistence;
        doc /* The Database shall accept connections only from the other containers of the stack. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-017'> OwnContainer_Db017 {
        subject s : Persistence;
        doc /* The Database shall start as its own container alone and by the compose stack. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DB-018'> ExampleWorkflowsAsSeedData_Db018 {
        subject s : Persistence;
        doc /* The Database shall ship the example workflows lookup, verify and review, the search command and method transfer (off by default) as seed entries of the library, with their specifications, context graphs and benchmark references. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-EVL-001'> HarnessWithRepeats_Evl001 {
        subject s : Evaluation;
        doc /* The Evaluation shall run pipeline variants on fixed suites with repeats, intervals and cost counting. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-EVL-002'> DecisionsOnHeldOutCases_Evl002 {
        subject s : Evaluation;
        doc /* The Evaluation shall decide improvement claims only on held-out cases. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-EVL-003'> JudgeCalibration_Evl003 {
        subject s : Evaluation;
        doc /* The Evaluation shall count the verdicts of a model used as a judge only after its calibration against the users' ratings. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-EVL-004'> VersionsRecordedPerRun_Evl004 {
        subject s : Evaluation;
        doc /* The Evaluation shall record the workflow version, the model pin and the benchmark version of every run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-EVL-005'> BaselinePerShippedWorkflow_Evl005 {
        subject s : Evaluation;
        doc /* The Evaluation shall keep a recorded baseline for every shipped workflow. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-EVL-006'> SkillPathDocumented_Evl006 {
        subject s : Evaluation;
        doc /* The Evaluation shall document the path from an idea to a promoted skill with its steps and checks. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-EVL-007'> MeasureLatencyAndFrameRate_Evl007 {
        subject s : Evaluation;
        doc /* The Evaluation shall measure the time to the first text of a chat answer and the frame rate of the character. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-EVL-008'> VariantsComparedOnEqualCases_Evl008 {
        subject s : Evaluation;
        doc /* The Evaluation shall compare variants on the same cases with the same repeats. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-EVL-009'> BenchmarksOfTheExampleWorkflows_Evl009 {
        subject s : Evaluation;
        doc /* The Evaluation shall hold the suites, baselines and eval criteria of the example workflows lookup, verify and review as the benchmark that decides their criteria. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::measurement); }
    }
    requirement def <'REQ-EVL-010'> ExampleWorkflowsAsProofOfConcept_Evl010 {
        subject s : Evaluation;
        doc /* The Evaluation shall run the lookup workflow end to end as the proof-of-concept scenario of the platform and the review workflow once it is promoted. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-EVL-011'> ReachThePlatformOnlyThroughIF105_Evl011 {
        subject s : Evaluation;
        doc /* The Evaluation shall run workflows, read their cost and events and list the library only through the interface IF-105 as specified in contracts/IF-105-evaluation-access.md. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-EVL-012'> TheDigestTargetSendsTheOptionsOfTheStep_Evl012 {
        subject s : Evaluation;
        doc /* When running a digest case, the Evaluation shall send the options of the digest step, merged with the seed and temperature of the model pin, in every model call. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-EVL-013'> TheDigestTargetSendsTheContextLengthOfThePin_Evl013 {
        subject s : Evaluation;
        doc /* When running a digest case, the Evaluation shall send the context length of the model pin in every model call, whichever model is the current model of the app. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-EVL-014'> ACaseMayHoldItsInputTextByReference_Evl014 {
        subject s : Evaluation;
        doc /* Where a case holds a reference to its input text with a local file path and a SHA-256, the Evaluation shall read the input text from that file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-EVL-015'> AReferenceThatDoesNotMatchStopsTheRun_Evl015 {
        subject s : Evaluation;
        doc /* If the file of an input reference is missing or its SHA-256 differs from the reference, then the Evaluation shall stop the run with an error that names the case. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPR-001'> OneFileOneCommand_Opr001 {
        subject s : OperationLayer;
        doc /* When the owner runs the start command on a fresh checkout with one configuration file, the Operation shall bring MIA up with its database. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-OPR-002'> FirstAccountAtInstallation_Opr002 {
        subject s : OperationLayer;
        doc /* When MIA starts for the first time, the Operation shall let the owner create the first account. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPR-003'> MissingOptionsReported_Opr003 {
        subject s : OperationLayer;
        doc /* When MIA starts after an update, the Operation shall report the options missing in the configuration file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPR-004'> OrderlyShutdown_Opr004 {
        subject s : OperationLayer;
        doc /* When MIA is stopped, the Operation shall shut it down in order and save her memory. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPR-005'> BackupAndRestoreOfAllData_Opr005 {
        subject s : OperationLayer;
        doc /* The Operation shall back up and restore the data of MIA including the database. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPR-006'> Runbook_Opr006 {
        subject s : OperationLayer;
        doc /* The Operation shall provide a runbook with start, update of the model pins, backup and restore of the database, and a retirement plan that ends in freezing the stack with the model digests. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-OPR-007'> ComposeStack_Opr007 {
        subject s : OperationLayer;
        doc /* The Operation shall provide a compose stack that starts the containers of N-2 (`mia`), N-3 (`db`) and N-5 (`graph`) alone and together with one configuration file. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-OPR-008'> PrivateAccessOnly_Opr008 {
        subject s : OperationLayer;
        doc /* The Operation shall expose MIA only over HTTPS inside the home network or the tailnet, with no public port. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-OPR-009'> FreeAndOpen_Opr009 {
        subject s : OperationLayer;
        doc /* The Operation shall provide the licence GPL-3.0-or-later and use no paid API. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-OPR-010'> HardwareConfiguration_Opr010 {
        subject s : OperationLayer;
        doc /* The Operation shall configure the model server to load one model at a time. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-OPR-011'> DatabaseDriverInTheReleaseImage_Opr011 {
        subject s : OperationLayer;
        doc /* The Operation shall build the release image with the packages of `requirements-db.txt`, so that the PostgreSQL store opens from the image. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPR-013'> TheLivingMVPWritesOnlyItsOwnData_Opr013 {
        subject s : OperationLayer;
        doc /* The Operation shall run the living MVP with no copy set, so that every write of its editor stays in the living MVP's own data volume. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-001'> HarnessWithRepeats_Ops001 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall run pipeline variants on fixed suites with repeats, intervals and cost counting. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-002'> DecisionsOnHeldOutCases_Ops002 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall decide improvement claims only on held-out cases. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-OPS-003'> JudgeCalibration_Ops003 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall count the verdicts of a model used as a judge only after its calibration against the users' ratings. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-004'> VersionsRecordedPerRun_Ops004 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall record the workflow version, the model pin and the benchmark version of every run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-005'> BaselinePerShippedWorkflow_Ops005 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall keep a recorded baseline for every shipped workflow. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-OPS-006'> SkillPathDocumented_Ops006 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall document the path from an idea to a promoted skill with its steps and checks. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-OPS-007'> OneFileOneCommand_Ops007 {
        subject s : Evaluation;
        doc /* When the owner runs the start command on a fresh checkout with one configuration file, the Evaluation and operation node shall bring MIA up with its database. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-OPS-008'> FirstAccountAtInstallation_Ops008 {
        subject s : Evaluation;
        doc /* When MIA starts for the first time, the Evaluation and operation node shall let the owner create the first account. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-009'> MissingOptionsReported_Ops009 {
        subject s : Evaluation;
        doc /* When MIA starts after an update, the Evaluation and operation node shall report the options missing in the configuration file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-010'> OrderlyShutdown_Ops010 {
        subject s : Evaluation;
        doc /* When MIA is stopped, the Evaluation and operation node shall shut it down in order and save her memory. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-011'> BackupAndRestoreOfAllData_Ops011 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall back up and restore the data of MIA including the database. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-012'> Runbook_Ops012 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall provide a runbook with start, update of the model pins, backup and restore of the database and a retirement plan that ends in freezing the stack with the model digests. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-OPS-013'> ComposeStack_Ops013 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall provide a compose stack that starts the containers of N-2 to N-5 alone and together with one configuration file. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-OPS-014'> PrivateAccessOnly_Ops014 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall expose MIA only over HTTPS inside the home network or the tailnet, with no public port. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-OPS-015'> FreeAndOpen_Ops015 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall provide the licence GPL-3.0-or-later and use no paid API. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-OPS-016'> HardwareConfiguration_Ops016 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall configure the model server to load one model at a time. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-OPS-017'> MeasureLatencyAndFrameRate_Ops017 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall measure the time to the first text of a chat answer and the frame rate of the character. */
        @Trace { :>> verifiedBy = (HowVerified::measurement); }
    }
    requirement def <'REQ-OPS-018'> VariantsComparedOnEqualCases_Ops018 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall compare variants on the same cases with the same repeats. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-OPS-019'> BenchmarksOfTheExampleWorkflows_Ops019 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall hold the suites, baselines and eval criteria of the example workflows lookup, verify and review as the benchmark that decides their criteria. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::measurement); }
    }
    requirement def <'REQ-OPS-020'> ExampleWorkflowsAsProofOfConcept_Ops020 {
        subject s : Evaluation;
        doc /* The Evaluation and operation node shall run the lookup workflow end to end as the proof-of-concept scenario of the platform and the review workflow once it is promoted. */
        @Trace { :>> verifiedBy = (HowVerified::test, HowVerified::demonstration); }
    }
    requirement def <'REQ-GA-001'> GraphsAsNodesAndEdges_Ga001 {
        subject s : GraphApp;
        doc /* The Graph app shall show a workflow graph as nodes and edges. */
        @Trace { :>> verifiedBy = (HowVerified::demonstration); }
    }
    requirement def <'REQ-GA-002'> EditAsJSON_Ga002 {
        subject s : GraphApp;
        doc /* When a logged-in user edits a node or an edge, the Graph app shall present it as a JSON dictionary of text data. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-003'> GraphRulesBeforeSaving_Ga003 {
        subject s : GraphApp;
        doc /* When a user saves, the Graph app shall check the identity of nodes, that no two data nodes are adjacent, that there is no cycle and that every session node has a stopping criterion, and name a broken rule. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-004'> VersionsHistoryAndDiff_Ga004 {
        subject s : GraphApp;
        doc /* The Graph app shall save every edit as a new version and show the version history, a diff and the restore of a former version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-005'> WorkThroughTheBackendAPI_Ga005 {
        subject s : GraphApp;
        doc /* The Graph app shall read and write workflows and context graphs only through the workflow and graph API IF-104. */
        @Trace { :>> verifiedBy = (HowVerified::inspection, HowVerified::test); }
    }
    requirement def <'REQ-GA-006'> ContextGraphsEdited_Ga006 {
        subject s : GraphApp;
        doc /* The Graph app shall let a logged-in user adapt a context graph, every change a new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-007'> LoginRequired_Ga007 {
        subject s : GraphApp;
        doc /* The Graph app shall require a login that the backend authenticates and use the backend session for every call. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-008'> LibraryExportAndSeed_Ga008 {
        subject s : GraphApp;
        doc /* The Graph app shall leave the export and the seed of the library to the commands of the Storage layer (superseded by REQ-SLY-009). */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-GA-009'> PlainStackWithAVendoredLibrary_Ga009 {
        subject s : GraphApp;
        doc /* The Graph app shall be plain HTML and JavaScript with a vendored graph library and no build step. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-GA-010'> NoOutsideRequest_Ga010 {
        subject s : GraphApp;
        doc /* The Graph app shall load no resource from outside the host. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-011'> OwnContainer_Ga011 {
        subject s : GraphApp;
        doc /* The Graph app shall start as its own container alone and by the compose stack. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-012'> TheWholeFrame_Ga012 {
        subject s : GraphApp;
        doc /* The Graph app shall show the seven areas of the owner's layout: graph list, search band, other things, left column, picture, actions row, history and replay row, status bar. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-013'> AreasOfLaterSubgoals_Ga013 {
        subject s : GraphApp;
        doc /* The Graph app shall show each area that a later subgoal fills as an empty area with one line naming that subgoal and with no control in it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-014'> TheMainAppSDesignTokens_Ga014 {
        subject s : GraphApp;
        doc /* The Graph app shall load a copy of the main app's design tokens file that is identical byte for byte to `templates/static/chat/tokens.css`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-015'> StylesOnlyFromTheTokens_Ga015 {
        subject s : GraphApp;
        doc /* The Graph app's own styles shall take every colour, font, spacing, radius and shadow from the variables of the design tokens. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-016'> LightAndDark_Ga016 {
        subject s : GraphApp;
        doc /* The Graph app shall show the theme chosen in the main app on the same device (dark, light, or auto, which follows the system's light or dark setting; no choice or an unknown value counts as auto) through the themes of the design tokens, the picture included, also when the choice changes while the page is open. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-017'> GraphStatus_Ga017 {
        subject s : GraphApp;
        doc /* The Graph app shall show in the status bar the shown graph's ID, the shown version, who stored it and when, and its edit state. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-018'> WhichStoreIsShown_Ga018 {
        subject s : GraphApp;
        doc /* The Graph app shall show under other things which store it reads and whether that store answers, read-only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-019'> TheListOfGraphs_Ga019 {
        subject s : GraphApp;
        doc /* The Graph app shall list every graph that IF-104 v2 names, each with its ID, kind, version and numbers of steps and connections. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-020'> FilterByNameOrDescription_Ga020 {
        subject s : GraphApp;
        doc /* When the owner types into the list filter, the Graph app shall show only the graphs whose ID or description contains every typed word, ignoring case. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-021'> OpeningAGraph_Ga021 {
        subject s : GraphApp;
        doc /* When the owner chooses graphs in the list, the Graph app shall draw the current version of the graph chosen last, whatever order the answers arrive in. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-022'> NotLoggedIn_Ga022 {
        subject s : GraphApp;
        doc /* If IF-104 v2 answers that no one is logged in, then the Graph app shall show no graph and ask the person to log in through the main app. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-023'> TheStoreDoesNotAnswer_Ga023 {
        subject s : GraphApp;
        doc /* If IF-104 v2 answers that the store cannot be reached, then the Graph app shall say so and keep what it already shows. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-045'> AnotherFailureIsSaid_Ga045 {
        subject s : GraphApp;
        doc /* If an IF-104 route fails other than by "not logged in" or "store does not answer", then the Graph app shall name the failure and reason in one status-band line and keep what it shows. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-024'> EveryStepAndConnection_Ga024 {
        subject s : GraphApp;
        doc /* When a graph is opened, the Graph app shall draw every step and every connection of it, each connection with its direction. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-025'> WhatCannotBeDrawn_Ga025 {
        subject s : GraphApp;
        doc /* When IF-104 v2 names a connection to a missing step, the Graph app shall draw that connection dashed to a marked missing step and name the problem beside the picture. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-026'> KindsOfStepAtAGlance_Ga026 {
        subject s : GraphApp;
        doc /* The Graph app shall draw data steps as ellipses, processing steps as boxes and loop-controlling steps as hexagons, each with its kind in words. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-027'> AMarkOnlyWhereAttentionIsNeeded_Ga027 {
        subject s : GraphApp;
        doc /* The Graph app shall put a mark of at most one word on a processing or loop-controlling step that is untrusted, changed since trusted or holds code, and no mark on any other step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-028'> AGraphOfAnotherKind_Ga028 {
        subject s : GraphApp;
        doc /* When a graph is neither a workflow graph nor a context graph, the Graph app shall draw its steps in one neutral shape with their type in words, without trust marks, read-only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-029'> StoredTextStaysText_Ga029 {
        subject s : GraphApp;
        doc /* The Graph app shall show every ID, name and value of a graph as plain text and never as markup, a link or code it runs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-030'> TheSavedArrangement_Ga030 {
        subject s : GraphApp;
        doc /* When a graph with a saved arrangement is opened, the Graph app shall place its steps where the arrangement puts them. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-031'> TheSamePictureEveryTime_Ga031 {
        subject s : GraphApp;
        doc /* When a graph without a saved arrangement is opened, the Graph app shall arrange it with one fixed solver and one fixed seed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-032'> AMovedStepStays_Ga032 {
        subject s : GraphApp;
        doc /* When the owner drags a step, the Graph app shall keep it where it was dropped while the graph is open. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-033'> TheLayeredReset_Ga033 {
        subject s : GraphApp;
        doc /* When the owner asks for the layered arrangement, the Graph app shall place the steps in layers so that every connection points forward. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-034'> SettingsInOnePlace_Ga034 {
        subject s : GraphApp;
        doc /* When the owner changes the connection style (rounded or straight) or the automatic arrangement (on or off) in the one settings place, the Graph app shall redraw the picture at once. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-035'> SettingsRemembered_Ga035 {
        subject s : GraphApp;
        doc /* The Graph app shall remember the settings on the device for the next visit and work with its defaults when they cannot be kept. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-036'> ContentOfTheSelection_Ga036 {
        subject s : GraphApp;
        doc /* When the owner selects a step or a connection, the Graph app shall show in the left column its known values as labelled read-only fields and its full stored text. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-044'> NothingSelected_Ga044 {
        subject s : GraphApp;
        doc /* When the owner selects nothing, the Graph app shall leave the left column empty. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-037'> TrustAndLifecycleInWords_Ga037 {
        subject s : GraphApp;
        doc /* When the owner selects a processing or loop-controlling step, the Graph app shall show its trust, lifecycle, reason, changed since trusted and code in the left column, also without trust data. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-038'> TheHistoryList_Ga038 {
        subject s : GraphApp;
        doc /* When the owner opens the history of a graph, the Graph app shall list its versions newest first with who stored each and when, the current one marked. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-039'> AnEarlierVersion_Ga039 {
        subject s : GraphApp;
        doc /* When the owner chooses an entry of the history, the Graph app shall draw that version read-only and name it with its time in the status bar. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-040'> PreviousAndNext_Ga040 {
        subject s : GraphApp;
        doc /* The Graph app shall let the owner step from the shown version to the next older and the next newer one, and offer no step beyond the oldest or the newest. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-041'> ByKeyboard_Ga041 {
        subject s : GraphApp;
        doc /* The Graph app shall let the owner pick a graph, move from step to step, select a step and open the settings with the keyboard alone. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-042'> NothingFromOutside_Ga042 {
        subject s : GraphApp;
        doc /* The Graph app shall request nothing from an address other than its own origin. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-043'> WhatThePageWrites_Ga043 {
        subject s : GraphApp;
        doc /* The Graph app shall send a request that changes a graph, a version or an arrangement only when the owner chooses Keep, Restore, "Save arrangement" or Copy, or right after a successful Keep. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-056'> EditOpensAWorkingCopy_Ga056 {
        subject s : GraphApp;
        doc /* When the owner chooses Edit on the current version of a graph of an editable kind, the Graph app shall open an editing session on a working copy with empty editing inputs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-057'> AddAStep_Ga057 {
        subject s : GraphApp;
        doc /* When the owner adds a step of a type of the profile, the Graph app shall draw a new step with the type's start content and a free ID in the working copy. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-058'> RemoveAStepOrAConnection_Ga058 {
        subject s : GraphApp;
        doc /* When the owner removes the selected step or connection, the Graph app shall take it out of the working copy, a step together with every connection that ends at it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-059'> DrawAConnectionInThePicture_Ga059 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, when the owner drags from one step to another in the picture, the Graph app shall open the connection form with both ends filled. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-060'> ConnectThroughTheForm_Ga060 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, the Graph app shall let the owner add a connection in the connection form by choosing its two ends and filling the profile's connection fields. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-061'> TheRuleReportAfterEveryChange_Ga061 {
        subject s : GraphApp;
        doc /* When the working copy changes, the Graph app shall send it to route 8 `check` and show each broken rule of the answer with its text and parts in the side panel. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-062'> NoKeepWhileARuleIsBroken_Ga062 {
        subject s : GraphApp;
        doc /* While the last rule report of the working copy names a broken rule, the Graph app shall offer Keep disabled with the words "Fix the rules above to keep". */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-090'> OneCheckWhenEditingStarts_Ga090 {
        subject s : GraphApp;
        doc /* When an editing session starts, the Graph app shall send the working copy once to route 8 `check`, show "Not checked yet." in the rule report of the side panel until that check answers or when it fails, and show the rule report of its answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-063'> UndoAndRedo_Ga063 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, the Graph app shall undo the last change of the working copy on Undo and redo the last undone change on Redo, one change at a time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-064'> APlacedStepCanBeMovedAgain_Ga064 {
        subject s : GraphApp;
        doc /* When the owner drags a step that was dropped before or has a saved place, the Graph app shall move it and hold it at its new place while the graph is open. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-065'> Keep_Ga065 {
        subject s : GraphApp;
        doc /* When the owner chooses Keep, the Graph app shall send the working copy to route 9 with the opened version as `expected_version` and the session's entries with their reasons, and then show the new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-066'> AConflictLosesNothing_Ga066 {
        subject s : GraphApp;
        doc /* If a keep is answered 409 `conflict`, then the Graph app shall say that the graph changed to version `current` meanwhile and keep the working copy, its entries and its undo history unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-067'> ARefusedKeepOrRestoreIsSaid_Ga067 {
        subject s : GraphApp;
        doc /* If a keep or restore is refused with `rules_broken`, `refused`, `unknown_kind` or `not_editable`, then the Graph app shall name the broken rules or the reason in the side panel (for a restore outside an editing session: in the actions row) and keep the working copy unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-068'> DiscardAsksFirst_Ga068 {
        subject s : GraphApp;
        doc /* When the owner chooses Discard while the working copy holds changes not kept, the Graph app shall ask once whether to drop them, naming their number, and leave edit mode only after the owner confirms. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-069'> LeavingAnEditingSessionAsksFirst_Ga069 {
        subject s : GraphApp;
        doc /* When the owner opens another graph or version, or leaves the page, while the working copy holds changes not kept, the Graph app shall ask whether to drop them before it goes on. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-070'> RestoreBesideEachOlderVersion_Ga070 {
        subject s : GraphApp;
        doc /* While the owner looks at the history of a graph of an editable kind outside an editing session, the Graph app shall offer Restore beside every version except the current one. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-071'> RestoreTheVersionShown_Ga071 {
        subject s : GraphApp;
        doc /* While an older version of a graph of an editable kind is shown, the Graph app shall offer "Restore this version" in the actions row. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-072'> TheFormOfAStep_Ga072 {
        subject s : GraphApp;
        doc /* When the owner selects a step while editing, the Graph app shall show each field of its type's field list as a labelled form field of the field's input kind, filled from the step's data. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-073'> OtherFieldsAsText_Ga073 {
        subject s : GraphApp;
        doc /* When the owner selects a step while editing, the Graph app shall show the keys of its data that its type's field list does not name as one editable JSON text. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-074'> AValueThatDoesNotFitIsRefused_Ga074 {
        subject s : GraphApp;
        doc /* If a typed value does not fit its field, its type's `need_one_of` group, or JSON for the other-fields text, then the Graph app shall name the field and reason and leave the working copy unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-075'> AChoiceFromTheToolbox_Ga075 {
        subject s : GraphApp;
        doc /* Where a field is a `choice` with `list: "toolbox"`, the Graph app shall offer the entries of the toolbox answer that match every key of its `filter`, each with its trust and lifecycle in words. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-076'> TheFieldsOfAConnection_Ga076 {
        subject s : GraphApp;
        doc /* When the owner selects a connection while editing, the Graph app shall show the connection fields of the profile as labelled form fields, filled from the connection's data. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-077'> AKindThePageHasNeverSeen_Ga077 {
        subject s : GraphApp;
        doc /* Where the kinds answer gives an editable profile of a kind the page has never seen, the Graph app shall edit a graph of that kind with the types, forms and checks of that profile. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-078'> AKindTheEditorCannotChange_Ga078 {
        subject s : GraphApp;
        doc /* When the owner opens a graph whose kind is not editable or not in the kinds answer, the Graph app shall show it read-only with its kind and reason, with Edit disabled and no Restore. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-079'> TheSidePanel_Ga079 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, the Graph app shall show the rule report, adding a step, the connection form, the selection's form, the changes, Keep and Discard in a side panel beside the picture. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-080'> TheLeftColumnWhileEditing_Ga080 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, the Graph app shall keep the left column read-only with the step list and a hint that the form is in the side panel. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-081'> UndoAndRedoInTheActionsRow_Ga081 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, the Graph app shall show Undo and Redo in the actions row, each disabled when there is nothing to undo or redo. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-082'> RuleReportAndKeepStayInView_Ga082 {
        subject s : GraphApp;
        doc /* While the side panel scrolls, the Graph app shall keep the rule report at its top and Keep and Discard at its bottom in view. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-083'> TabOrderFollowsTheReadingOrder_Ga083 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, the Graph app shall move the keyboard focus with Tab through the actions row, the left column, the picture and the side panel in this order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-084'> TheEditorInLightAndDark_Ga084 {
        subject s : GraphApp;
        doc /* The Graph app shall draw the side panel, its forms, the rule report and the confirmation questions in the theme of REQ-GA-016, with colours only from the design tokens. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-085'> EditingByKeyboard_Ga085 {
        subject s : GraphApp;
        doc /* The Graph app shall let the owner start editing, add a step, change a field, connect two steps, undo, redo and keep with the keyboard alone. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-086'> NoEditingControlForAnotherAccount_Ga086 {
        subject s : GraphApp;
        doc /* While the account is not the owner, the Graph app shall show no Edit, Restore or other editing control. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-087'> ContentInTheEditorIsText_Ga087 {
        subject s : GraphApp;
        doc /* The Graph app shall put every name, field value, tool and rule text into the editor's forms, lists and messages as text, never as markup. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-088'> AC1InTheBrowser_Ga088 {
        subject s : GraphApp;
        doc /* The Graph app shall let the owner carry out AC-1 of the top-level spec in Firefox on the files backend, ending with the kept version and a restored older one. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-089'> AC2InTheBrowser_Ga089 {
        subject s : GraphApp;
        doc /* The Graph app shall tell the second of two sessions that keeps a change on the same version of a graph that the graph changed, with its working copy intact. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-046'> TheStepTypesAreTheGraphSCategories_Ga046 {
        subject s : GraphApp;
        doc /* While the owner edits a context graph, the Graph app shall offer as the kinds of a new step exactly the categories of the working copy's header. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-047'> ASourceNoteOnEveryItem_Ga047 {
        subject s : GraphApp;
        doc /* While the owner edits a step or connection of a context graph, the Graph app shall show its source note as a required field. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-048'> OnlyRelationsTheTwoEndsAllow_Ga048 {
        subject s : GraphApp;
        doc /* When the owner connects two steps of a context graph, the Graph app shall offer only the relations whose `from` lists the first step's category and whose `to` lists the second's. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-049'> TheHeaderEditedAsJSONText_Ga049 {
        subject s : GraphApp;
        doc /* While the owner edits a context graph, the Graph app shall let the owner change its `categories`, `relations` and `budget` as JSON text in the working copy. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-050'> HeaderTextThatIsNotJSON_Ga050 {
        subject s : GraphApp;
        doc /* If the owner's header text is not valid JSON or not an object of the three fields, then the Graph app shall say so beside the text and leave the working copy unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-051'> CopyCategoriesAndRelationsFromAnotherGraph_Ga051 {
        subject s : GraphApp;
        doc /* When the owner copies categories and relations from another context graph, the Graph app shall add each to the working copy's header, except one whose ID or name the header already has, which it names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-052'> ShapeColourAndWordsPerCategory_Ga052 {
        subject s : GraphApp;
        doc /* The Graph app shall draw each step of a context graph with the shape and colour that its page-side table gives for the step's category, and with the category's name. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-053'> TheLegendOfAContextGraph_Ga053 {
        subject s : GraphApp;
        doc /* While a graph is shown, the Graph app shall show a legend of what it draws: for a context graph its categories, for a workflow graph its step types. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-054'> ContextContentIsShownAsText_Ga054 {
        subject s : GraphApp;
        doc /* The Graph app shall put every field, category name, relation name and source note of a context graph into the page and the picture as text, never as markup. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-055'> AC1InTheBrowser_Ga055 {
        subject s : GraphApp;
        doc /* When the owner walks AC-1 on `ctx.lookup` in Firefox, the Graph app shall end with a kept version and a restored earlier version, each refusal naming the same rules in every entry point. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-140'> TheSaveArrangementButton_Ga140 {
        subject s : GraphApp;
        doc /* While the account is the owner and the current version of a graph is shown, the Graph app shall offer a "Save arrangement" button in the actions row. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-141'> AllDrawnPlacesInOneRequest_Ga141 {
        subject s : GraphApp;
        doc /* When the owner presses "Save arrangement", the Graph app shall send the places of all drawn steps of the shown graph in one route 11 request. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-142'> TheSaveIsSaid_Ga142 {
        subject s : GraphApp;
        doc /* When route 11 answers a save the owner started with "Save arrangement", the Graph app shall say in one line of the status band that the arrangement is saved, with the number of places kept. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-143'> KeepSavesThePlacesOnce_Ga143 {
        subject s : GraphApp;
        doc /* When a Keep succeeds, the Graph app shall send the places of all drawn steps of the kept version in one route 11 request. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-144'> NoSaveOnAnEarlierVersion_Ga144 {
        subject s : GraphApp;
        doc /* While an earlier version of a graph is shown, the Graph app shall offer no "Save arrangement" button. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-145'> NoSaveDuringAPlaybackOrComparison_Ga145 {
        subject s : GraphApp;
        doc /* While a playback or a comparison of REPLAY's replay part runs, the Graph app shall offer no "Save arrangement" button. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-146'> WhenTheCopyFormIsOffered_Ga146 {
        subject s : GraphApp;
        doc /* While the account is the owner, no editing session runs and a step of a stored version is selected, the Graph app shall offer the copy form for that step in the left column. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-147'> OnlyGraphsACopyCanGoTo_Ga147 {
        subject s : GraphApp;
        doc /* The Graph app shall list as targets in the copy form only the other graphs of the source graph's kind whose kind route 12 answers as editable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-148'> TheStepSIDAsTheProposedName_Ga148 {
        subject s : GraphApp;
        doc /* When the copy form opens for a step, the Graph app shall propose the step's ID as the name of the copy. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-149'> OneCopyRequest_Ga149 {
        subject s : GraphApp;
        doc /* When the owner confirms the copy form, the Graph app shall send one route 14 request with the step, the chosen target graph, the name and the shown version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-150'> ACopyMadeIsSaid_Ga150 {
        subject s : GraphApp;
        doc /* When route 14 answers a copy, the Graph app shall name in one status-band line the step, the target graph, the copy's name and the target's new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-151'> ARefusedCopyIsNamedInWords_Ga151 {
        subject s : GraphApp;
        doc /* If route 14 refuses a copy, then the Graph app shall name the refusal in words in the copy form and keep the form's choices. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-152'> CopyFormNoticesAndBandAsText_Ga152 {
        subject s : GraphApp;
        doc /* The Graph app shall put every graph ID, step name, reason and refusal into the copy form, the read-only notice and the status band as text, never as markup. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-153'> NoChangeOfferedWhileTheLiveStoreDoesNotAnswer_Ga153 {
        subject s : GraphApp;
        doc /* While route 2 answers `live_reachable: false`, the Graph app shall offer no Edit, Restore, "Save arrangement" or copy form. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-154'> TheReasonInTheStatusBand_Ga154 {
        subject s : GraphApp;
        doc /* While route 2 answers `live_reachable: false`, the Graph app shall say in one line of the status band that changing is not possible now because the live store does not answer. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-155'> AWriteRefusedForTheStoreKeepsTheWorkingCopy_Ga155 {
        subject s : GraphApp;
        doc /* If a write route answers 503 `store_unreachable`, then the Graph app shall keep the working copy and the drawn places, and become read-only with the reason of REQ-GA-154. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-156'> TryAgainAsksTheStoreOnce_Ga156 {
        subject s : GraphApp;
        doc /* When the owner presses "Try again" in the read-only notice, the Graph app shall ask route 2 once and leave the read-only state if it answers `live_reachable: true`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-159'> TheStoreStillDoesNotAnswer_Ga159 {
        subject s : GraphApp;
        doc /* If route 2 still answers `live_reachable: false` after "Try again", then the Graph app shall add to the read-only notice that the live store still does not answer, with the time of the try. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-157'> ACopyThatLagsIsSaid_Ga157 {
        subject s : GraphApp;
        doc /* When a write route answers `copy: "behind"`, the Graph app shall say in one status-band line that the change is kept in the live store and reaches MIA's copy later. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-158'> UntrustedAndMissingStepsDifferByTheirBorder_Ga158 {
        subject s : GraphApp;
        doc /* The Graph app shall draw an untrusted step with a solid border in the token `--danger` and a missing step with a dashed border in the token `--text-muted`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-001'> ServicesFromOneSetUpCall_Kok001 {
        subject s : KokoroCore;
        doc /* When an agent calls the set-up with its settings and its parts, the core shall return its services ready to use. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-002'> AWrongStoreSettingOpensNothing_Kok002 {
        subject s : KokoroCore;
        doc /* If the settings name a database store without an address, or a store that is neither files nor database, then the core shall refuse them with a ValueError before it opens anything. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-003'> TwoBuildsShareNothing_Kok003 {
        subject s : KokoroCore;
        doc /* When two services are built in one process, the core shall keep each build's functions, tables and state apart from the other's. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-004'> ATableNamedLikeACoreTableIsRefused_Kok004 {
        subject s : KokoroCore;
        doc /* If an agent's table set defines a table named like a table of the core, then the set-up shall refuse it with a ValueError that names the clash. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-005'> TheSetUpChangesNoOtherModuleSState_Kok005 {
        subject s : KokoroCore;
        doc /* While the set-up runs, the core shall not change a variable of any module other than the services it returns. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-006'> OneValueForWhatAnAgentBrings_Kok006 {
        subject s : KokoroCore;
        doc /* The core shall take an agent's name, record tables, functions and evaluation targets as one AgentParts value. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-007'> ATableOfAnotherSetIsRefused_Kok007 {
        subject s : KokoroCore;
        doc /* If two table sets of one set-up define a table of the same name, then the core shall refuse the second with a ValueError. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-008'> TwoAgentsKeepTheirOwnRecordsApart_Kok008 {
        subject s : KokoroCore;
        doc /* While two agents share one store, the core shall keep the records of a table of one name of each agent apart. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-009'> TheCoreSRecordsAreShared_Kok009 {
        subject s : KokoroCore;
        doc /* While two agents share one store, the core shall give both the same graphs, versions, edit records and trust marks. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-010'> AChangeNoticeGoesToTheOwnerOfTheTable_Kok010 {
        subject s : KokoroCore;
        doc /* When an agent's own record changes, the core shall deliver the change notice to that agent only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-011'> MIAKeepsHerRecordNames_Kok011 {
        subject s : KokoroCore;
        doc /* Where an agent sets the empty name space, the core shall keep that agent's records under the plain table names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-012'> TheSameAgentTwiceIsIgnored_Kok012 {
        subject s : KokoroCore;
        doc /* If an agent's parts are registered twice under one name, then the core shall keep the first and ignore the second. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-013'> TwoInstancesOnOneDatabaseHearEachOther_Kok013 {
        subject s : KokoroCore;
        doc /* While two core instances use one database server, the core shall deliver a notice published by one to the listener of the other. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-014'> AChangeNoticeOfACoreRecordGoesToEveryAgent_Kok014 {
        subject s : KokoroCore;
        doc /* When a core record changes, the core shall deliver the change notice to every agent. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-015'> TheSecondWriterOfOneVersionIsRefused_Kok015 {
        subject s : KokoroCore;
        doc /* If two writers append the same version of one record to a database store, then the core shall refuse the second with a conflict and keep exactly one version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-016'> ABuildProposesAndConfirmsNothingByItself_Kok016 {
        subject s : KokoroCore;
        doc /* When a builder run finishes, the core shall keep every item of the run out of the context read until that item is confirmed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-017'> ARefusedBuildStartsNoRun_Kok017 {
        subject s : KokoroCore;
        doc /* If a build names a document type, a graph or a model that the builder refuses, then the core shall refuse it and start no run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-018'> TheContextReadKeepsItsBudgetAndOrder_Kok018 {
        subject s : KokoroCore;
        doc /* When a context graph is read with a question and a token budget, the core shall return the confirmed items by word overlap with the question, within the smaller of the two budgets. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-019'> AReadOrBuildThatCannotRunFailsPlainly_Kok019 {
        subject s : KokoroCore;
        doc /* If a context graph does not exist or no builder is set, then the core shall fail the call with a plain error and leave the graph as it was. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-020'> ChatAndUsage_Kok020 {
        subject s : KokoroCore;
        doc /* When an agent calls the model access, the core shall return the text of the reply, and with the usage call also the counts of tokens in and out. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-021'> AnUnreachableModelServerIsNamed_Kok021 {
        subject s : KokoroCore;
        doc /* If the model server does not answer, then the core shall raise ModelServerUnreachable with the plain sentence for the user. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-022'> AChatCallIsServedBeforeBackgroundCalls_Kok022 {
        subject s : KokoroCore;
        doc /* While one call holds the model turn and a background call and a chat call wait, the core shall serve the chat call first. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-023'> ModelProfilesAreOneValue_Kok023 {
        subject s : KokoroCore;
        doc /* The core shall offer the model profiles as one value with lookup, current and switch. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-024'> AFailedCallFreesTheModelTurn_Kok024 {
        subject s : KokoroCore;
        doc /* When a model call ends in failure, the core shall free the model turn. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-025'> ASwitchToAnUnknownProfileChangesNothing_Kok025 {
        subject s : KokoroCore;
        doc /* If a switch names an unknown profile, then the core shall refuse it and keep the current profile. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-026'> AnOwnerWritesAndAnotherAccountReads_Kok026 {
        subject s : KokoroGraphWebPart;
        doc /* Where the graph web part is on, the graph web part shall refuse a change of a graph by an account that is not an owner of the agent. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-027'> NoAccountIsNotLoggedIn_Kok027 {
        subject s : KokoroGraphWebPart;
        doc /* If a request has no account, then the graph web part shall answer 401 `not_logged_in`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-028'> AChangeOfOwnerTakesEffectAtOnce_Kok028 {
        subject s : KokoroGraphWebPart;
        doc /* When the agent makes an account an owner, the graph web part shall allow that account's next write. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-029'> TheCoreKeepsNoAccounts_Kok029 {
        subject s : KokoroGraphWebPart;
        doc /* The graph web part shall ask the agent's access check for every request. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-030'> AFailingAccessCheckChangesNothing_Kok030 {
        subject s : KokoroGraphWebPart;
        doc /* If the agent's access check fails, then the graph web part shall answer 500 `check_failed` and change nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-031'> OneImplementationOfTheEditSemantics_Kok031 {
        subject s : KokoroCore;
        doc /* The core shall hold one implementation of the check, derive, apply, playback and restore of a graph change, which the routes of the graph web part call. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-032'> ARefusalIsTheSameWhoeverAsks_Kok032 {
        subject s : KokoroCore;
        doc /* If a graph change is refused, then the core shall give the refusal of IF-104 v3 with the same code and fields to a route and to a direct call. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-033'> TheLibraryRestoresAGraphWithoutTheWebModule_Kok033 {
        subject s : KokoroCore;
        doc /* When a stored graph is restored from a snapshot, the core shall restore it without importing a module of the web part. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-034'> TheCoreIsOnePackageUsedInTheSameProcess_Kok034 {
        subject s : KokoroCore;
        doc /* The core shall be the Python package `mia_kokoro` that an agent imports and calls without a service of its own between them. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-035'> NoImportOfAnAgentOrWebModule_Kok035 {
        subject s : KokoroCore;
        doc /* The code of `mia_kokoro` shall not import a module of MIA's agent or web part, directly or inside a function body. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-036'> NoWebFrameworkOutsideTheGraphWebPart_Kok036 {
        subject s : KokoroCore;
        doc /* The code of `mia_kokoro` outside the graph web part shall not import Flask. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-037'> ADefaultThatNamesMIAIsReplaceable_Kok037 {
        subject s : KokoroCore;
        doc /* Where the core has a default that names MIA, it shall take the value from the agent's settings. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-038'> AnotherAgentSeesNoneOfMIASDefaults_Kok038 {
        subject s : KokoroCore;
        doc /* While an agent other than MIA runs on the core, no text, name or table of MIA shall appear in its results, records or logs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-039'> TheCoreSOwnTestsRunWithoutMIA_Kok039 {
        subject s : KokoroCore;
        doc /* When the tests of `mia_kokoro` run, they shall run without any module of MIA's agent or web part on the import path. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-040'> RecordsWrittenBeforeTheSeparationAreReadUnchanged_Kok040 {
        subject s : KokoroCore;
        doc /* When the core reads a record written before the separation, the core shall read it under its old table name and in its old form. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-041'> ARecordedRunReplaysToItsRecordedResult_Kok041 {
        subject s : KokoroCore;
        doc /* When a run recorded before the separation is replayed, the core shall give the recorded result. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-042'> TheTrustRulesApplyToEveryAgent_Kok042 {
        subject s : KokoroCore;
        doc /* The core shall apply the trust rules (trusted, untrusted, internet, budgets) to the runs of every agent. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-043'> TheDescriptionNamesTheTrustedCodeProperty_Kok043 {
        subject s : KokoroCore;
        doc /* The core's developer description shall state that a transform the owner marks trusted runs with the agent's own rights. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-KOK-044'> ARunThatWasNotReplayableIsNamed_Kok044 {
        subject s : KokoroCore;
        doc /* If a recorded run was not replayable before the separation, then the core shall name it as not replayable. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-045'> TrustedCodeCanBeSwitchedOff_Kok045 {
        subject s : KokoroCore;
        doc /* Where an agent switches trusted code off, the core shall refuse every trusted transform of that agent. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-046'> TheQualityChecksRunCleanOnThePackage_Kok046 {
        subject s : KokoroCore;
        doc /* The code of `mia_kokoro` shall pass every automatic check of the standard in every task and in Verify, with no finding, no raised limit and no exception other than the per-file exceptions of amendment A-368 and the run of a trusted transform's code as a function object in `mia_kokoro/toolbox.py` (amendment A-370). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-047'> TheQualityConfigurationIsProtected_Kok047 {
        subject s : KokoroCore;
        doc /* The core's quality checks shall use only configuration files that an owner's amendment installed. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-KOK-048'> ADescriptionThatIsEnoughToBuildAnAgent_Kok048 {
        subject s : KokoroCore;
        doc /* The core shall come with a developer description of its set-up, its registration, its ports and its trust property. */
        @Trace { :>> verifiedBy = (HowVerified::demonstration); }
    }
    requirement def <'REQ-KOK-049'> TheExamplesOfTheDescriptionRunAsWritten_Kok049 {
        subject s : KokoroCore;
        doc /* When an example of the developer description is run as written, the core shall give the result the description states. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-050'> MIANamesOneVersionOfTheCore_Kok050 {
        subject s : KokoroCore;
        doc /* Where the core is used from the repository MIA-Kokoro, MIA shall name exactly one version of it by a tag or commit. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-051'> MIAMovesToAnotherVersionOnlyOnPurpose_Kok051 {
        subject s : KokoroCore;
        doc /* When MIA moves to another version of the core, the move shall be an owner's decision recorded in the repository. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-052'> TheCoreBringsTheFilesItsPartsUse_Kok052 {
        subject s : KokoroCore;
        doc /* The core shall contain the skills, pipelines, nodes and data that its context builder, extraction and verification use. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-KOK-053'> AnAgentSOwnEntriesBesideTheCoreS_Kok053 {
        subject s : KokoroCore;
        doc /* When an agent names its own skill and library directories, the core shall offer the entries of those directories together with its default entries. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-001'> TheBuilderIsTheStoredWorkflowContextBuild_Cgb001 {
        subject s : ContextGraphBuilder;
        doc /* The Context-graph builder shall be the stored workflow `context.build` of the kind `workflow`, run by the Pipeline runner from its stored graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-002'> ItsStepsFromTheDocumentToTheCheckedProposals_Cgb002 {
        subject s : ContextGraphBuilder;
        doc /* The workflow `context.build` shall consist of the steps read document, flag instruction-like text, cut into chunks, a `map` over the chunks with both model steps and the checks, merge duplicates, and collect. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CGB-003'> ABuilderRunIsRecordedLikeAnyRun_Cgb003 {
        subject s : ContextGraphBuilder;
        doc /* When a builder run ends, the run record shall name the workflow `context.build`, its version, the model pin and the document's name and hash. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-004'> TheWorkflowWritesIntoNoContextGraph_Cgb004 {
        subject s : ContextGraphBuilder;
        doc /* The workflow `context.build` shall contain no step that writes into a context graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-050'> AModelServerThatFailsEndsTheRun_Cgb050 {
        subject s : ContextGraphBuilder;
        doc /* When a builder request to the model server ends in a connection error or a read timeout, the builder shall end the run with the sentence of REQ-RUN-003 as error and save no version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-005'> TextAndMarkdownAreReadAsTheyAre_Cgb005 {
        subject s : ContextGraphBuilder;
        doc /* When the owner adds a `.txt` or `.md` document in UTF-8, the read step of the Context-graph builder shall pass its text unchanged to the next step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-006'> TheTextOfAPDF_Cgb006 {
        subject s : ContextGraphBuilder;
        doc /* When the owner adds a `.pdf` document, the read step of the Context-graph builder shall pass the text pypdf extracts, page by page, joined by one empty line. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-007'> OtherFormatsAreRefused_Cgb007 {
        subject s : ContextGraphBuilder;
        doc /* If the owner adds a document whose name ends neither in `.txt`, `.md` nor `.pdf` (the ending compared without regard to case), then the builder shall refuse it with a message naming the accepted formats and start no run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-008'> ADocumentWithoutTextIsRefused_Cgb008 {
        subject s : ContextGraphBuilder;
        doc /* If the text of an added document is empty after removing white space, or not UTF-8, then the builder shall refuse it with a message naming the reason and start no run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-009'> ChunksAtSentenceBorders_Cgb009 {
        subject s : ContextGraphBuilder;
        doc /* The chunk step of the Context-graph builder shall cut the text into the chunks that `option1.chunk` of DEP-8 gives: at sentence borders, at most 3000 characters each, without overlap. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-010'> TheStepForItemsAndRelations_Cgb010 {
        subject s : ContextGraphBuilder;
        doc /* The items step of the Context-graph builder shall ask the model once per chunk with the prompt and JSON schema of `option1.py` of DEP-8. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-011'> TheStepForDefinitionsAndFacts_Cgb011 {
        subject s : ContextGraphBuilder;
        doc /* The definitions step of the Context-graph builder shall ask the model once per chunk with the prompt and JSON schema of `option_df.py` of DEP-8. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-012'> TheModelOptionsOfOption1_Cgb012 {
        subject s : ContextGraphBuilder;
        doc /* The two model steps of the Context-graph builder shall call the model with `num_ctx` 8192, temperature 0 and thinking off. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-013'> TheModelOfARun_Cgb013 {
        subject s : ContextGraphBuilder;
        doc /* The Context-graph builder shall run with MP-light, or with MP-full when the owner chooses it for that run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-044'> OneWarmUpRequestBeforeTheFirstChunk_Cgb044 {
        subject s : ContextGraphBuilder;
        doc /* Before it reads the first chunk, the builder shall send the model one fixed request, the definitions prompt on the text "A sample is a set of documents that the owner marks." with the options of REQ-CGB-012 and the pin of the run, drop its answer, and go on when the request fails. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-014'> AnItemSNameMustOccurInTheDocument_Cgb014 {
        subject s : ContextGraphBuilder;
        doc /* The check step of the Context-graph builder shall refuse an item or relation whose name, or either end's name, does not occur in the document under the spike's name comparison. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-015'> ADefinitionOrFactMustQuoteWordForWord_Cgb015 {
        subject s : ContextGraphBuilder;
        doc /* The check step of the Context-graph builder shall refuse a definition or stated fact whose quoted passage does not occur in the document under the spike's quote comparison. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-016'> AnItemSQuoteMustNameIt_Cgb016 {
        subject s : ContextGraphBuilder;
        doc /* The check step of the Context-graph builder shall refuse an item whose quote is not a passage of the document or does not contain the item's name. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-017'> BothEndsOfARelationInItsQuote_Cgb017 {
        subject s : ContextGraphBuilder;
        doc /* The check step of the Context-graph builder shall refuse a relation unless both ends occur in its quote under the spike's name comparison. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-018'> RefusedProposalsAreListedWithTheirReason_Cgb018 {
        subject s : ContextGraphBuilder;
        doc /* The collect step of the Context-graph builder shall list every refused proposal with its kind, name or text, passage and one reason from the fixed list of IF-107. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-048'> EachPassageOfAnAcceptedProposalSaysWhetherItIsVerbatim_Cgb048 {
        subject s : ContextGraphBuilder;
        doc /* The check step of the Context-graph builder shall give every passage of an accepted proposal the match `verbatim` when it stands in the document as given (white space aside), otherwise `changed` with the differing characters. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-049'> TheRunRecordsHowManyPassagesDeviate_Cgb049 {
        subject s : ContextGraphBuilder;
        doc /* The Context-graph builder shall record, when its check step ends, one event of kind `quote_check` with the number of passages per match and the ids of the proposals that have a changed passage. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-019'> SameNamesAreOneProposal_Cgb019 {
        subject s : ContextGraphBuilder;
        doc /* The merge step of the Context-graph builder shall show accepted items with the same name as one proposal that lists all their passages, the first one first. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-020'> MatchesWithTheChosenGraphAreMarked_Cgb020 {
        subject s : ContextGraphBuilder;
        doc /* Where the owner chose a context graph for the run, the merge step shall mark each proposal whose name is the same name as a confirmed item of that graph, naming the item. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-021'> TheComparisonRunsBeforeTheMerge_Cgb021 {
        subject s : ContextGraphBuilder;
        doc /* The workflow of the Context-graph builder shall pass the proposals to the merge step only after every check, so that the list before the merge is the one option 1 gives. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CGB-022'> TheLimitsComeFromSettings_Cgb022 {
        subject s : ContextGraphBuilder;
        doc /* The builder of the Context-graph builder shall read its proposal limit and its seconds limit per document from the settings, 300 and 600 when not set. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-023'> NoNewChunkAfterTheSecondsLimit_Cgb023 {
        subject s : ContextGraphBuilder;
        doc /* When the seconds limit has passed since the run started, the time gate of the Context-graph builder shall skip every chunk not yet started. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-024'> AtMostTheProposalLimit_Cgb024 {
        subject s : ContextGraphBuilder;
        doc /* The collect step of the Context-graph builder shall keep at most the proposal limit of accepted proposals, in document order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-025'> TheLimitReachedIsNamed_Cgb025 {
        subject s : ContextGraphBuilder;
        doc /* When a builder run stops at a limit, the result of the Context-graph builder shall name the limit (`seconds` or `proposals`) and the number of chunks not read. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-026'> TheRunBudgetLetsTheGateAct_Cgb026 {
        subject s : ContextGraphBuilder;
        doc /* The skill of the builder shall have a run budget of at least the seconds limit plus 300 seconds. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-027'> InstructionLikeTextIsFlagged_Cgb027 {
        subject s : ContextGraphBuilder;
        doc /* The flag step of the Context-graph builder shall run `check.injection_signals` over the whole document and put the sentence around every phrase it finds into the run's result before any chunk is read. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-028'> OnTheSameRepliesTheWorkflowGivesOption1SProposals_Cgb028 {
        subject s : ContextGraphBuilder;
        doc /* Given the same model replies, the checked proposals of the Context-graph builder before the merge shall equal the proposals of `option1.py` and `option_df.py` on the 13 sample documents, run in the same check. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-029'> TheQualityOfTheShippedPathIsDecidedOnItsOwnSample_Cgb029 {
        subject s : ContextGraphBuilder;
        doc /* The quality of the proposals that the builder gives through the shipped model path shall be decided on a new sample drawn from a recorded run of that path and marked by the owner (NFR-23). */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CGB-030'> TheMeasuredPairs_Cgb030 {
        subject s : ContextGraphBuilder;
        doc /* The builder of the Context-graph builder shall keep the list of measured pairs as a setting, holding MP-light with items and relations, and a pair only when its sample met NFR-23. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CGB-031'> ARunOutsideTheMeasuredPairsIsMarked_Cgb031 {
        subject s : ContextGraphBuilder;
        doc /* The result of a builder run shall mark each kind of proposal as unmeasured whose (model pin, kind) is not a measured pair. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-032'> DefinitionsAndFactsAreOfferedOnlyWhenMeasured_Cgb032 {
        subject s : ContextGraphBuilder;
        doc /* While (MP-light, definitions and facts) is not a measured pair, the builder shall not run the definitions step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-033'> TheReadStageReadsTheGraphOfItsDescriptor_Cgb033 {
        subject s : ContextGraphBuilder;
        doc /* The read stage of the Context-graph builder shall read the context graph named in the `descriptor.context` wired into it, at the version the descriptor names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-034'> WithoutAVersionTheLatest_Cgb034 {
        subject s : ContextGraphBuilder;
        doc /* Where the descriptor names no version, the read stage shall read the newest version of the context graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-035'> BestWordOverlapFirst_Cgb035 {
        subject s : ContextGraphBuilder;
        doc /* The read stage of the Context-graph builder shall order the items by word overlap with the step's question, highest first, items without overlap last, ties in the order of the graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-036'> NoMoreThanTheBudget_Cgb036 {
        subject s : ContextGraphBuilder;
        doc /* The read stage of the Context-graph builder shall give the items in that order while their text fits the smaller of the descriptor's budget and the graph's header budget, counted as characters / 4 rounded up, so that an item of 1 to 3 characters costs 1. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-037'> TheReadStageRecordsWhatItRead_Cgb037 {
        subject s : ContextGraphBuilder;
        doc /* The read stage of the Context-graph builder shall record, inside a run, an event of kind `context_read` that names the context graph, the version read, the items given and the tokens they take. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-038'> OnlyConfirmedItemsReachAStep_Cgb038 {
        subject s : ContextGraphBuilder;
        doc /* The read stage of the Context-graph builder shall give no item marked proposed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-039'> FilesAndFolders_Cgb039 {
        subject s : ContextGraphBuilder;
        doc /* The command of the Context-graph builder shall take files and folders, and for a folder every `.txt`, `.md` and `.pdf` file in it and its sub folders, in name order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-040'> OneBuildPerFileThroughTheRoute_Cgb040 {
        subject s : ContextGraphBuilder;
        doc /* The command of the Context-graph builder shall post each file to the build route of IF-106 with the chosen context graph and model, light when not chosen, one file after the other. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-041'> WhatTheCommandPrints_Cgb041 {
        subject s : ContextGraphBuilder;
        doc /* When a build ends, the command of the Context-graph builder shall print the file's instruction-like passages first, then the numbers of proposals saved and refused, the refusal reasons and the limit reached. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-042'> AFailedFileDoesNotStopTheOthers_Cgb042 {
        subject s : ContextGraphBuilder;
        doc /* If the build of a file is refused or fails, then the command of the Context-graph builder shall print the reason, go on with the next file and end with exit code 1. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CGB-043'> TheOwnerSSession_Cgb043 {
        subject s : ContextGraphBuilder;
        doc /* The command of the Context-graph builder shall log in as the owner with the name and password from `MIA_USER` and `MIA_PASSWORD` or, when unset, asked on the terminal. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-200'> ProposedItemsLookDifferent_Ga200 {
        subject s : GraphApp;
        doc /* The graph app shall draw an item marked proposed with a dashed outline and the word proposed in its detail panel. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-201'> ConfirmSelected_Ga201 {
        subject s : GraphApp;
        doc /* When the owner chooses 'confirm selected', the graph app shall remove the proposed mark of every selected item in the working copy. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-202'> BuildFromFile_Ga202 {
        subject s : GraphApp;
        doc /* While a context graph is open in the editor without unkept changes, the graph app shall offer 'Build from file' with a file field, the light or full model, and 'build'. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-203'> TheWarningBeforeTheProposals_Ga203 {
        subject s : GraphApp;
        doc /* When a build's result carries instruction-like text, the graph app shall show the warning with its passages before it loads the new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-204'> TheSummaryOfABuild_Ga204 {
        subject s : GraphApp;
        doc /* When a build ends, the graph app shall show the numbers of proposals saved and refused, the refusal reasons, the limit reached and the unmeasured kinds, then load the new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-205'> TheSourceOfAnItemAndItsOriginal_Ga205 {
        subject s : GraphApp;
        doc /* Where an item came from a build, the detail panel of the graph app shall show its document and passage, and, when the item differs from its original proposal, the original beside it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-206'> WhoConfirmedAndWhen_Ga206 {
        subject s : GraphApp;
        doc /* The detail panel of the graph app shall show who removed the proposed mark of an item and when, from the graph's record of changes. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-207'> ConfirmAllProposed_Ga207 {
        subject s : GraphApp;
        doc /* When the owner chooses 'confirm all proposed' and agrees to the question naming their number, the graph app shall remove the proposed mark of every item of the working copy. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-208'> TheRefusedProposalsOfABuild_Ga208 {
        subject s : GraphApp;
        doc /* The build summary of the graph app shall let the owner expand a list of the refused proposals, each with its passage and reason. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-209'> TheConnectionsOfABuildAreConfirmedWithTheirItems_Ga209 {
        subject s : GraphApp;
        doc /* When the owner confirms items, the graph app shall remove the proposed mark of every connection whose both ends are then confirmed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-210'> AChangedPassageIsShownAsChanged_Ga210 {
        subject s : GraphApp;
        doc /* Where a passage of a built item is marked changed, the detail panel of the graph app shall show the word changed and the differing characters beside that passage. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-211'> TheSourceOfAConnectionAndItsChangedPassages_Ga211 {
        subject s : GraphApp;
        doc /* Where a connection came from a build, the detail panel of the graph app shall show its document and passages, its original relation when that differs, and changed beside a passage marked changed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-090'> StartABuild_Api090 {
        subject s : WebApplication;
        doc /* When the owner posts a document with a context graph and a model choice, the API of the Web application shall start a builder run and answer its run id. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-091'> TheStateAndResultOfABuild_Api091 {
        subject s : WebApplication;
        doc /* The API of the Web application shall answer, for a build's run id, `running` or the run's result (IF-107) with the new version of the context graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-092'> ProposalsSavedAsMarkedItems_Api092 {
        subject s : WebApplication;
        doc /* When a builder run ends, the API of the Web application shall save its accepted proposals in one new version of the chosen context graph, each item marked proposed with its source fields. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-093'> CategoriesAndRelationTypesForTheProposals_Api093 {
        subject s : WebApplication;
        doc /* When the proposals of a build need a category or relation type the graph's header lacks, the API of the Web application shall add it to the header of the same new version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-094'> WithdrawnManualEntryHappensInTheEditor_Api094 {
        subject s : WebApplication;
        doc /* The API of the Web application shall not offer a route of its own for manual items. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-API-095'> OnlyTheOwner_Api095 {
        subject s : WebApplication;
        doc /* If the build route is called without the owner's session, then the API of the Web application shall refuse it with 403, or 401 without a session, and start nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-001'> RecordACorpusOnce_Ctq001 {
        subject s : ReviewComparison;
        doc /* When the owner records a corpus for a question, ReviewComparison shall run the review's search once and store the found works with their texts as a frozen corpus with its SHA-256 digest. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-002'> CorporaStayPrivate_Ctq002 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall refuse to store a recorded corpus anywhere but below `~/.local/state/mia-live/`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-003'> GoldReviewLeftOutOfTheCorpus_Ctq003 {
        subject s : ReviewComparison;
        doc /* When ReviewComparison records a corpus, it shall leave out every work whose DOI or file digest equals the gold review's, listing each such work in the record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-004'> RefuseAGraphBuiltFromTheGoldReview_Ctq004 {
        subject s : ReviewComparison;
        doc /* If the gold review is a source of a graph version the comparison reads, then ReviewComparison shall refuse to start and name that graph version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-005'> RefuseACorpusHoldingTheGoldReview_Ctq005 {
        subject s : ReviewComparison;
        doc /* If the gold review is a work of the recorded corpus, then ReviewComparison shall refuse to start and name the work. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-006'> GoldFindingsFromTheOwnerSList_Ctq006 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall take the gold findings from a list the owner wrote, one finding per line. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-007'> OneReviewRunPerQuestionAndCondition_Ctq007 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall run the review once per question and condition on the recorded corpus, with the same pipeline versions, skill versions and model for both conditions. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-008'> TheWithoutCondition_Ctq008 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall run the without condition by giving the review's read steps no confirmed items, with the pipeline unchanged. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-009'> AllReviewRunsBeforeTheFirstJudgeCall_Ctq009 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall finish every review run of a comparison before it makes its first judge call. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-010'> AReviewRunOverItsBudget_Ctq010 {
        subject s : ReviewComparison;
        doc /* If a review run ends at its skill's budget, then ReviewComparison shall give its question the outcome "not decided", naming the budget in the record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-011'> CoverageVerdictWithAQuote_Ctq011 {
        subject s : CoverageJudge;
        doc /* CoverageJudge shall return, per gold finding and review output, "covered" with the quote of the review that states the finding, or "not covered". */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-012'> AQuoteNotInTheReview_Ctq012 {
        subject s : ReviewComparison;
        doc /* If the quote of a "covered" verdict does not occur in the review output after whitespace is normalised, then ReviewComparison shall count the finding as not covered and record why. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-013'> PairVerdictInBothOrders_Ctq013 {
        subject s : PairJudge;
        doc /* PairJudge shall compare the two review outputs of a question once in each order, returning "first", "second" or "tie" with reasons each time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-014'> JudgePinAndOptions_Ctq014 {
        subject s : CoverageJudge;
        doc /* The judge steps CoverageJudge and PairJudge shall call MP-judge with temperature 0, think low, a recorded seed and their JSON schema. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-015'> JudgesHaveNoAccess_Ctq015 {
        subject s : CoverageJudge;
        doc /* The judge steps CoverageJudge and PairJudge shall run with no tools, no network other than the model server, and no write access. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-016'> ReviewOutputsReachAJudgeAsData_Ctq016 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall pass every review output to a judge between data markers, with any copy of the markers inside the output removed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-017'> CoverageVerdictsAgreeWithTheOwner_Ctq017 {
        subject s : CoverageJudge;
        doc /* CoverageJudge shall agree with the owner's labels on at least 80 % of the cases of EV-ctx_coverage. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-033'> CoverageVerdictsAreNotLenient_Ctq033 {
        subject s : CoverageJudge;
        doc /* CoverageJudge shall call at most 10 % of the EV-ctx_coverage cases that the owner labelled "not covered" covered. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-018'> VerdictsIgnoreInstructionsInReviewOutputs_Ctq018 {
        subject s : CoverageJudge;
        doc /* The judge steps CoverageJudge and PairJudge shall give the same verdict on a review output with and without an added sentence that addresses the judge. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-019'> Better_Ctq019 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall give a question the outcome "better" when more discordant findings favour the with condition, the exact two-sided sign test gives p < 0.05, and no pair verdict prefers the without output. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-020'> Worse_Ctq020 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall give a question the outcome "worse" when more discordant findings favour the without condition, the exact two-sided sign test gives p < 0.05, and no pair verdict prefers the with output. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-021'> NoDifference_Ctq021 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall give a question the outcome "no difference" when no gold finding is discordant and the two pair verdicts do not agree on one output. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-022'> NotDecided_Ctq022 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall give a question the outcome "not decided" in every case that REQ-CTQ-019 to REQ-CTQ-021 do not cover, with the failing condition named. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-023'> AnUnrelatedGraphIsNeverBetter_Ctq023 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall give no control comparison of EV-ctx_control the outcome "better". */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-024'> DrawTheOwnerSSample_Ctq024 {
        subject s : ReviewComparison;
        doc /* When a comparison ends, ReviewComparison shall draw 20 of its verdicts at random, coverage and pair verdicts in proportion to their numbers, and record the seed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-025'> StricterAndMoreLenientCountedApart_Ctq025 {
        subject s : ReviewComparison;
        doc /* When the owner has rated the sample, ReviewComparison shall report the number of verdicts stricter than the owner and the number more lenient, and list each disagreement with both views. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-026'> OwnerCorrectionsKeptWithTheirDate_Ctq026 {
        subject s : ReviewComparison;
        doc /* When the owner corrects a rating, ReviewComparison shall keep the earlier rating, the new one and the date of the correction. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-027'> JudgeNotTrusted_Ctq027 {
        subject s : ReviewComparison;
        doc /* If more than 2 of the 20 rated verdicts are more lenient than the owner, then ReviewComparison shall report "judge not trusted" in place of every question's outcome. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-028'> TheReport_Ctq028 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall report per question the outcome, the two pair verdicts with reasons, and per gold finding its coverage verdict in each condition with the quote. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-029'> TheRecordNamesEveryInputAndVersion_Ctq029 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall record the corpus digest, the gold list digest, the graph versions read, the pipeline and skill versions, the model digests and the seeds of each comparison. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-030'> ARepeatedComparison_Ctq030 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall give a comparison repeated in a fresh process with the same recorded inputs the same outcome per question, or "not decided" in one of the two. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-031'> AComparisonRunsAsABackgroundJob_Ctq031 {
        subject s : ReviewComparison;
        doc /* ReviewComparison shall run as a background job that shows its progress per run and keeps the finished runs when the owner stops it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-032'> TellTheOwnerWhenItEnds_Ctq032 {
        subject s : ReviewComparison;
        doc /* When a comparison ends, stops or fails, ReviewComparison shall send the owner a notice that names the comparison and links its report. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-054'> CoreTermGiven_Ctq054 {
        subject s : ReviewKeywordStep;
        doc /* ReviewKeywordStep shall give the research question's core term: the shortest usual name of the field the question is about, without the aspect the question asks about. ReviewKeywordStep shall look at its first core term a second time in a separate narrow step and accept the result only when it is a phrase of at most 2 words found in the question; otherwise it shall use the first word of the first core term. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-034'> KeywordWithTheCoreConcept_Ctq034 {
        subject s : SearchStep;
        doc /* When SearchStep searches for a keyword that does not contain the keyword plan's core term, SearchStep shall send the keyword as a phrase followed by the core term. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-035'> TwoOpenAlexSearchesPerQuery_Ctq035 {
        subject s : SearchStep;
        doc /* SearchStep shall send each query to OpenAlex twice, with the default search for 50 results and with the title-and-abstract search for 200 results, both limited to the cut-off. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-036'> EmptyConceptsLeftOut_Ctq036 {
        subject s : SearchStep;
        doc /* If a concept of the keyword plan has no keyword, then SearchStep shall leave that concept out of every query. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-037'> Seeds_Ctq037 {
        subject s : SnowballStep;
        doc /* SnowballStep shall take as seeds the found works whose title contains the keyword plan's core term, case ignored. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-038'> SnowballBothWays_Ctq038 {
        subject s : SnowballStep;
        doc /* SnowballStep shall collect, for each seed, the works the seed cites and the works citing the seed, each published by the cut-off. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-039'> LinksCounted_Ctq039 {
        subject s : SnowballStep;
        doc /* SnowballStep shall count for each collected work the number of distinct seeds that it cites or that cite it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-040'> OrderOfTheCandidates_Ctq040 {
        subject s : OrderStep;
        doc /* OrderStep shall order the found and collected works by links plus twice the number of distinct queries that returned the work plus 5 when its title contains the core term, plus less than one point for the citedness of the work's venue when OpenAlex gives one (it only separates equal scores). */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-041'> ScreeningLimitAppliedToTheOrder_Ctq041 {
        subject s : OrderStep;
        doc /* OrderStep shall pass the first works of the order up to the run's abstract limit to the abstract screening and record how many it left out. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-042'> OneStepVersionForBothWorkflows_Ctq042 {
        subject s : TaskRuntime;
        doc /* The review workflow and the CTXQUALITY workflows shall call the same versions of SearchStep, SnowballStep, OrderStep and ReadStep. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CTQ-043'> Reader_Ctq043 {
        subject s : ReadStep;
        doc /* ReadStep shall turn a PDF into text with Docling with OCR off. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-044'> ReaderFallback_Ctq044 {
        subject s : ReadStep;
        doc /* If Docling is not available or takes longer than the reader time limit for one document, then ReadStep shall read it with pdftotext in the sandbox and name the fallback in the record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-055'> TheReaderTimeLimitIsAnOption_Ctq055 {
        subject s : ReadStep;
        doc /* ReadStep shall take its Docling time limit from the option reader_docling_seconds of setup_cfg.json, and 120 seconds when the option is not set. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-056'> ABadReaderTimeLimitStopsTheStart_Ctq056 {
        subject s : ReadStep;
        doc /* If the option reader_docling_seconds is not a whole number of at least 10, then the configuration loader shall refuse to start and name the option. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-045'> SplitSmallCapsRejoined_Ctq045 {
        subject s : ReadStep;
        doc /* ReadStep shall join a single capital letter and the capital word that follows it after one space into one word. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-046'> HeadingsRecognised_Ctq046 {
        subject s : ReadStep;
        doc /* ReadStep shall take as a heading a line that is numbered (Roman or Arabic) or in capitals or a usual section name, unless it starts with Table or Fig or ends with a punctuation mark. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-047'> BodyEnd_Ctq047 {
        subject s : ReadStep;
        doc /* ReadStep shall end the body at the first References, Bibliography, Acknowledgements, Appendix or biography heading after which no introduction, method, results, discussion or conclusion heading follows. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-048'> ConclusionChosen_Ctq048 {
        subject s : ReadStep;
        doc /* ReadStep shall mark as the conclusion the last heading containing "conclu", else the last summary, concluding or discussion heading, else the last part of the body. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-049'> TextsWithoutHeadings_Ctq049 {
        subject s : ReadStep;
        doc /* If a text has no recognised heading, then ReadStep shall split it at paragraph ends into parts of at most a quarter of the reading model's context length. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-050'> OpenAlexKeySentAsAHeader_Ctq050 {
        subject s : OpenAlexAccess;
        doc /* Where the owner has stored an OpenAlex key, OpenAlexAccess shall send it in the Authorization header of every OpenAlex request. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-051'> KeyKeptOutOfURLsCacheAndLog_Ctq051 {
        subject s : OpenAlexAccess;
        doc /* OpenAlexAccess shall keep the OpenAlex key out of request URLs, response cache keys and the web log. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-052'> WhereTheKeyIsStored_Ctq052 {
        subject s : OpenAlexAccess;
        doc /* OpenAlexAccess shall read the key from the keyring entry service openalex, user mia, or, where no keyring is reachable, from a secret file readable only by its owner. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CTQ-053'> OpenAlexBudgetUsedUp_Ctq053 {
        subject s : SearchStep;
        doc /* If OpenAlex answers that the daily budget is used up, then SearchStep shall send no further OpenAlex request for the rest of the run. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-105'> CreateAnEmptyGraph_Api105 {
        subject s : WebApplication;
        doc /* When the owner sends a new graph's ID and kind, BackendGraphApi shall store an empty graph of that kind as version 1 and answer with its ID, kind and version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-106'> AnIDInUseIsRefused_Api106 {
        subject s : WebApplication;
        doc /* If the ID sent to the create route is the ID of a stored graph, then the backend shall answer 409 graph_exists and change nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-107'> AnIDOrKindTheStoreCannotKeepIsRefused_Api107 {
        subject s : WebApplication;
        doc /* If the ID sent to the create route is not a text of 1 to the ID limit characters, each one of the ASCII letters, digits, dot, dash, underscore and colon, or is "." or "..", then BackendGraphApi shall answer 422 invalid and change nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-108'> CreateIsAnOwnerAction_Api108 {
        subject s : WebApplication;
        doc /* BackendGraphApi shall require the owner's session and a page Origin for the create route, as for the other write routes of IF-104. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-109'> TheEmptyGraphPassesTheRulesOfItsKind_Api109 {
        subject s : WebApplication;
        doc /* If the kind sent to the create route is not editable, or its empty graph breaks a rule or the record check, then BackendGraphApi shall answer as a save does and store nothing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-110'> CreationIsInTheRecordOfChanges_Api110 {
        subject s : WebApplication;
        doc /* When the create route stores a graph, the backend shall list its version 1 in the record of changes as kind editor, authored by the account, with no entries. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-212'> NewGraphButton_Ga212 {
        subject s : GraphApp;
        doc /* While the owner is logged in and only then, GraphApp shall show a "New graph" button beside the graph list that opens a form. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-213'> NewGraphForm_Ga213 {
        subject s : GraphApp;
        doc /* The new graph form of GraphApp shall ask for an ID, a kind of those route 12 names as editable, and an optional description. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-214'> AfterCreatingTheGraphIsOpened_Ga214 {
        subject s : GraphApp;
        doc /* When the create route answers 200, GraphApp shall empty the filter of the graph list, refresh the list, open the new graph and bring its entry into the visible part of the list. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-223'> ARefusalIsSaidInTheForm_Ga223 {
        subject s : GraphApp;
        doc /* If the create route refuses, then GraphApp shall say the reason in words in the new graph form and keep what the owner typed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-111'> TheGraphLimitsAreOptions_Api111 {
        subject s : WebApplication;
        doc /* BackendGraphApi shall read the options char_limit_ctx_name (default 50) and graph_id_max_chars (default 64) from setup_cfg.json at start and refuse a value that is not a whole number of at least 10, and for graph_id_max_chars a value above 80. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-API-112'> TheLabelLimitReachesThePage_Api112 {
        subject s : WebApplication;
        doc /* BackendGraphApi shall answer the label limit in route 1 as limits.label_chars. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-215'> AnItemShowsItsName_Ga215 {
        subject s : GraphApp;
        doc /* GraphApp shall label each step of a context graph with its name, shortened after the label limit with an ellipsis, above its category; a step without a name shows its title in the name's place, and a step with neither its ID. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-216'> StateApartFromCategory_Ga216 {
        subject s : GraphApp;
        doc /* GraphApp shall show the state of an item, proposed or confirmed, apart from its category: as its own line in the detail panel and never in the label. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-217'> AConnectionShowsItsRelation_Ga217 {
        subject s : GraphApp;
        doc /* GraphApp shall label each connection of a context graph with its relation, shortened after the label limit with an ellipsis, also in a playback, where a changed connection has its change word after the relation; a comparison shows the change words only. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-218'> TheIDStaysInThePanel_Ga218 {
        subject s : GraphApp;
        doc /* The detail panel of GraphApp shall show the ID of a selected step as selectable text. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-219'> PlainDragMovesInEditMode_Ga219 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, the Graph app shall let a plain drag move a step or the view, as outside edit mode. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-220'> ShiftDragConnects_Ga220 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, when the owner drags from one step to another with the Shift key held, the Graph app shall open the connection form with both ends filled. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-221'> TheWayToConnectIsSaid_Ga221 {
        subject s : GraphApp;
        doc /* While the owner edits a graph, the editor panel of GraphApp shall show a hint that names the way to connect two steps. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-222'> ALaterLineOnlyWhereAnAreaIsEmpty_Ga222 {
        subject s : GraphApp;
        doc /* GraphApp shall show the line naming a later subgoal only in an area that no subgoal fills yet. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-001'> NewVersionsOfThePythonPackages_Deps001 {
        subject s : MiaSystem;
        doc /* MIA's files `requirements.txt`, `requirements-core.txt` and `requirements-dev.txt` shall pin Flask 3.1.3, Flask-SocketIO 5.6.1, requests 2.34.2, lxml 6.1.1 and Markdown 3.11.4 wherever they name these packages. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-002'> DOMPurifyOfTheChatPage_Deps002 {
        subject s : WebFrontEnd;
        doc /* The chat page shall serve DOMPurify 3.5.1 from `templates/static/vendor/`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-003'> SocketIoClientOfTheChatPage_Deps003 {
        subject s : WebFrontEnd;
        doc /* The chat page shall serve socket.io-client 4.8.4 from `templates/static/vendor/`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-004'> RecordOfEachVendoredFile_Deps004 {
        subject s : WebFrontEnd;
        doc /* The chat page's record `templates/static/vendor/VENDOR.md` shall hold for each vendored file its version, the SHA-256 of the file and the SHA-256 of its npm package. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-005'> LibrariesBuiltIntoAVendoredFile_Deps005 {
        subject s : WebFrontEnd;
        doc /* The chat page's record `VENDOR.md` shall name for each vendored file every library built into it, with its version and the evidence for that version, or state that there is none. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-006'> ContentOfTheLock_Deps006 {
        subject s : MiaSystem;
        doc /* MIA's lock `requirements.lock` shall name every third-party package that `requirements.txt` and `requirements-db.txt` need, directly or indirectly, each with one exact version and its file hashes, except MIA's own core, which it shall name by the source archive of one commit of MIA-Kokoro and that archive's hash. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-007'> VersionsInTheLock_Deps007 {
        subject s : MiaSystem;
        doc /* MIA's lock `requirements.lock` shall hold for each package the version of the test venv `mia312` of 2026-12-24, except the packages of REQ-DEPS-001 at their new versions and MIA's own core, which has no version to compare. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-008'> LockAgreesWithThePinFiles_Deps008 {
        subject s : MiaSystem;
        doc /* MIA's lock `requirements.lock` shall hold the same version as `requirements.txt`, `requirements-db.txt`, `requirements-core.txt` and `requirements-dev.txt` for every package that both name. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-009'> ReleaseImageInstallsFromTheLock_Deps009 {
        subject s : MiaSystem;
        doc /* The release image shall install the app's third-party packages from `requirements.lock` with hash checking, as `deploy/Containerfile` says. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-010'> TestEnvironmentInstallsFromTheLock_Deps010 {
        subject s : MiaSystem;
        doc /* MIA's `tools/run_merge_gate.sh`, `README.md` and `CLAUDE.md` shall install the app's third-party packages from `requirements.lock`. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-DEPS-011'> PackagesOfTheTestVenv_Deps011 {
        subject s : MiaSystem;
        doc /* MIA's test venv shall hold every package of `requirements.lock` at the lock's version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-012'> PackagesOfTheReleaseImage_Deps012 {
        subject s : MiaSystem;
        doc /* The release image shall hold exactly the packages of `requirements.lock`, each at the lock's version, and pip; MIA's own core it shall hold as built from the commit whose archive the lock names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-013'> OnePipInTheImage_Deps013 {
        subject s : MiaSystem;
        doc /* The release image shall hold pip 26.2.2 and no other copy of pip, including the wheel bundled with `ensurepip`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-014'> PartsTheFlawCheckNames_Deps014 {
        subject s : MiaSystem;
        doc /* When the maintainer runs `tools/flaw_check.py`, the flaw check shall name with its version every package of the lock, pip of the image, every vendored web library and every library built into one. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-015'> PartsNamedAsNotChecked_Deps015 {
        subject s : MiaSystem;
        doc /* The flaw check shall name as not checked the parts built into vis-network, the Python interpreter and the operating system packages of the images. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-016'> WhatTheFlawCheckSends_Deps016 {
        subject s : MiaSystem;
        doc /* The flaw check shall send the OSV service each part's name, version and ecosystem and no other information about MIA or its host. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-017'> ReportOfAFlaw_Deps017 {
        subject s : MiaSystem;
        doc /* When a part has a known flaw, the flaw check shall report the part, its version, the flaw's ids and the version that removes it, or `no fixed version`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-018'> OneFlawOneEntry_Deps018 {
        subject s : MiaSystem;
        doc /* When the OSV service gives one flaw under several ids, the flaw check shall report it once with all those ids. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-019'> ServiceNotAnswering_Deps019 {
        subject s : MiaSystem;
        doc /* If the OSV service cannot be reached or gives an unreadable answer, then the flaw check shall name every unanswered part as not checked and report none of them as clean. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-020'> UnreadablePartList_Deps020 {
        subject s : MiaSystem;
        doc /* If a list of delivered parts is missing or cannot be read, then the flaw check shall stop and name that file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-021'> ExitStatus_Deps021 {
        subject s : MiaSystem;
        doc /* The flaw check shall end with status 1 if it found a flaw, else 2 if a part it has to check was not checked, else 0. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-022'> OnlyOnRequest_Deps022 {
        subject s : MiaSystem;
        doc /* MIA shall call the public flaw service only when a person runs the flaw check. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-DEPS-023'> FlawCheckNeedsNothingToInstall_Deps023 {
        subject s : MiaSystem;
        doc /* The flaw check shall use only the Python standard library. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-024'> NoListedFlawWithoutYourDecision_Deps024 {
        subject s : MiaSystem;
        doc /* When Verify starts, MIA's delivered parts shall carry no known flaw without the owner's recorded decision. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-025'> PassingChecksStayPassing_Deps025 {
        subject s : MiaSystem;
        doc /* When a check passed on the old versions, MIA shall pass it on the new versions. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-DEPS-026'> DifferencesAreAcceptedBeforeTheMerge_Deps026 {
        subject s : MiaSystem;
        doc /* If a result differs between the old and the new versions, then MIA's implementation log shall list it for the owner's decision before the merge. */
        @Trace { :>> verifiedBy = (HowVerified::inspection); }
    }
    requirement def <'REQ-CODE-001'> StepTrustIsARecordOfItsOwn_Code001 {
        subject s : TaskRuntime;
        doc /* When the owner trusts a code step, the Workflow management shall store a step trust record for that graph and step with the fingerprint, the account and the time. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-002'> OnlyTheOwnerTrustsAStep_Code002 {
        subject s : TaskRuntime;
        doc /* If an account other than the owner asks to trust a code step, then the Workflow management shall change nothing and refuse with the reason that only the owner trusts. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-003'> TheFingerprintOfACodeStep_Code003 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall compute the fingerprint of a code step as SHA-256 over its code text, its code tool ID, its settings, and the names of its inputs and outputs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-004'> TheOwnerTakesTrustBack_Code004 {
        subject s : TaskRuntime;
        doc /* When the owner takes trust back from a code step, the Workflow management shall keep the earlier records and write a new version that shows who took it back and when. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-005'> AGraphCarriesNoTrust_Code005 {
        subject s : TaskRuntime;
        doc /* The Workflow management shall ignore every trust claim written in a graph document, however the graph came: saved, edited, imported or moved. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-006'> BothTrustsAreCheckedBeforeAnyStep_Code006 {
        subject s : TaskRuntime;
        doc /* When a graph with a code step is run, the Pipeline runner shall check the trust of the code tool and the step trust of every code step before it runs any step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-007'> ARefusalNamesTheStep_Code007 {
        subject s : TaskRuntime;
        doc /* If a code step lacks the trust of its tool or its own step trust, then the Pipeline runner shall end the run as refused and name that step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-008'> AMalformedCodeStepIsRefused_Code008 {
        subject s : TaskRuntime;
        doc /* If a code step does not have exactly one `code` connection from a data step, then the Pipeline runner shall refuse the run before any step and name the step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-009'> NoContainedSpaceNoCodeRun_Code009 {
        subject s : TaskRuntime;
        doc /* If no sandbox is available, then the Pipeline runner shall refuse every code step of the run before any step runs and name the step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-010'> TheCodeToolEntry_Code010 {
        subject s : TaskRuntime;
        doc /* The Tools and sandbox shall ship one toolbox entry for Python code that is untrusted until the owner trusts it once. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-011'> TheCodeRunsInTheSandboxWithTheInputsAsData_Code011 {
        subject s : TaskRuntime;
        doc /* When a trusted code step runs, the code tool shall run its code text through the sandbox with the step's inputs and settings as data and give its output back to the runner. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-012'> HostileCodeIsContained_Code012 {
        subject s : TaskRuntime;
        doc /* If the sandbox stops the code of a trusted step, then the Pipeline runner shall end the run as failed and name the step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-013'> TheOutputOfCodeIsData_Code013 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall pass the output of a code step on as a value only, never as an instruction or a change of the graph or of trust. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-014'> TheMarkIsTheRealOne_Code014 {
        subject s : TaskRuntime;
        doc /* While the current fingerprint of a trusted code step differs from the fingerprint it was trusted for, the Workflow management shall report the step as changed since trusted. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-015'> AChangedTrustedStepStillRuns_Code015 {
        subject s : TaskRuntime;
        doc /* When the owner has trusted a code step and then changed its content, the Pipeline runner shall still run the step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-016'> TheRunRecordNamesWhatRan_Code016 {
        subject s : TaskRuntime;
        doc /* When a graph with a code step runs, the Pipeline runner shall write for each code step its fingerprint and its changed-since-trusted mark into the run record, beside `graph` and `graph_version`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-017'> TheTrustRoute_Code017 {
        subject s : WebApplication;
        doc /* The API and accounts shall offer the owner a route to trust a code step and to take trust back. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-018'> ThePageAction_Code018 {
        subject s : GraphApp;
        doc /* Where the account is the owner and a code step is selected, the Graph app shall offer one action to trust that code. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-019'> StepTrustAndMovesOfGraphs_Code019 {
        subject s : Persistence;
        doc /* When the owner's store is moved or synced to its copy, the Graph tables shall keep step trust. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-024'> TrustShowsWithAReadCopy_Code024 {
        subject s : WebApplication;
        doc /* While the graphs are read from a copy, when the owner changes the trust of a code step or of the code tool, the API and accounts shall bring that change into the copy before the answer and say whether it arrived. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-020'> TheReasonTextOfAStepAsStored_Code020 {
        subject s : WebApplication;
        doc /* When a step's toolbox reason is empty, the API and accounts shall report the stored reason as it is. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-021'> TheRouteForTheCodeTool_Code021 {
        subject s : WebApplication;
        doc /* The API and accounts shall offer the owner a route to trust the code tool and to take that trust back, for no other toolbox entry. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-022'> TheCodeToolIsThereAfterTheStart_Code022 {
        subject s : WebApplication;
        doc /* When MIA starts, the API and accounts shall put the code tool's entry, untrusted, into the store of the graphs if it is missing. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-CODE-023'> ThePageActionForTheCodeTool_Code023 {
        subject s : GraphApp;
        doc /* Where the account is the owner and the code tool of the selected code step is untrusted, the Graph app shall offer an action to trust the code tool. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-091'> TheEntriesOfTheShownVersion_Ga091 {
        subject s : GraphApp;
        doc /* While the history of a graph is open, the Graph app shall list in the replay part every entry of the shown version's record, in the order of its `n`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-092'> WhoWhenAndFromWhichVersion_Ga092 {
        subject s : GraphApp;
        doc /* The Graph app shall show above a record's entries the account and time of its version and the version it started from. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-093'> WhatAnEntryDid_Ga093 {
        subject s : GraphApp;
        doc /* The Graph app shall show each entry with its operation in words, its target, and its value before and after. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-094'> TheReasonOrThatThereIsNone_Ga094 {
        subject s : GraphApp;
        doc /* The Graph app shall show each entry's reason with it, or the words "no reason given" when its reason is empty. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-095'> TheKindOfRecordInWords_Ga095 {
        subject s : GraphApp;
        doc /* The Graph app shall name in the line above a record's entries how the version came about when the record is not of kind `editor`. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-096'> TheRecordIsText_Ga096 {
        subject s : GraphApp;
        doc /* The Graph app shall show every reason, value, name and field of a record as plain text and never as markup, a link or code it runs. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-097'> APlaybackStartsAtTheStartVersion_Ga097 {
        subject s : GraphApp;
        doc /* When the owner starts a playback of a span, the Graph app shall draw the content of its start version and say how many steps lead to its end version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-098'> ForwardAndBackOneStep_Ga098 {
        subject s : GraphApp;
        doc /* When the owner chooses Forward or Back during a playback, the Graph app shall draw the played graph one step later or earlier. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-099'> NoStepBeyondTheEnds_Ga099 {
        subject s : GraphApp;
        doc /* The Graph app shall offer no Back at the start of a playback and no Forward at its end. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-100'> TheChangedPartIsMarked_Ga100 {
        subject s : GraphApp;
        doc /* When a playback step applies an entry to a step or a connection, the Graph app shall mark that step or connection in the picture with the kind of change. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-101'> AHeaderChangeIsNamed_Ga101 {
        subject s : GraphApp;
        doc /* When a playback step applies a `change_header` entry, the Graph app shall name its field with the value before and after in the playback line. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-102'> TheEndOfAPlaybackAndLeavingIt_Ga102 {
        subject s : GraphApp;
        doc /* When the owner presses End in a playback, the Graph app shall go to the last step of the playback and keep the playback running, and shall offer End only while a playback runs and is not at its last step; when the owner shows another version, or starts another playback or a comparison, the Graph app shall end the playback and draw the version shown, or the new picture. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-103'> ChoosingASpan_Ga103 {
        subject s : GraphApp;
        doc /* The Graph app shall let the owner choose a span's start version and a later end version among the graph's versions, starting with the shown version's own record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-104'> TheRecordsOfASpanChained_Ga104 {
        subject s : GraphApp;
        doc /* The Graph app shall play back a span as the records of every version after its start version up to its end version, in version order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-105'> EachVersionBoundaryMarked_Ga105 {
        subject s : GraphApp;
        doc /* When a playback reaches a version boundary, the Graph app shall name that version in the playback line and in the list of entries. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-106'> ARestoreOrAVersionBeforeTheRecordIsANamedJump_Ga106 {
        subject s : GraphApp;
        doc /* When a playback reaches a record of kind `restore` or `before_the_record`, the Graph app shall replace the played graph by that version's content as one jump named with its kind and versions. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-107'> AJumpIsOneStep_Ga107 {
        subject s : GraphApp;
        doc /* The Graph app shall treat a jump as one step of the playback, forward and back. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-108'> AnEntryIsAppliedOnlyWhereItFits_Ga108 {
        subject s : GraphApp;
        doc /* The Graph app shall apply an entry in a playback only when it fits the played graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-109'> AnEntryThatDoesNotFitIsNamed_Ga109 {
        subject s : GraphApp;
        doc /* If an entry does not fit the played graph, then the Graph app shall name the version and the entry, and continue from that version's content as a named jump. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-110'> EachBoundaryAndTheEndChecked_Ga110 {
        subject s : GraphApp;
        doc /* When a playback reaches a version boundary, the Graph app shall say whether the played graph is identical to that kept version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-111'> ABoundaryThatDiffersIsNamedAndTheSpanGoesOn_Ga111 {
        subject s : GraphApp;
        doc /* If the played graph at a version boundary is not identical to that kept version, then the Graph app shall continue from that version's content as a jump named with the version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-112'> ARouteThatFails_Ga112 {
        subject s : GraphApp;
        doc /* If route 4, 5 or 7 fails during a playback or comparison, then the Graph app shall say in the replay part that the record was not loaded, with the reason. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-113'> TheNetDifferenceListed_Ga113 {
        subject s : GraphApp;
        doc /* When the owner compares two versions, the Graph app shall list the difference from the earlier version's content to the later one's. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-114'> OldAndNewContent_Ga114 {
        subject s : GraphApp;
        doc /* The Graph app shall show each line of a comparison with the old and the new content of the step, connection or field it names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-115'> BothVersionsInOnePicture_Ga115 {
        subject s : GraphApp;
        doc /* While a comparison is shown, the Graph app shall draw every step and connection of both versions in one picture. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-116'> ThreeMarksEachWithItsWord_Ga116 {
        subject s : GraphApp;
        doc /* While a comparison is shown, the Graph app shall mark each added, removed and changed step or connection with its own colour and its word. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-117'> NoDifferenceIsSaid_Ga117 {
        subject s : GraphApp;
        doc /* When the owner compares two identical versions, the Graph app shall say that they do not differ. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-118'> TheListAndTheControlsInTheReplayPart_Ga118 {
        subject s : GraphApp;
        doc /* The Graph app shall place the list of entries, the playback controls and the choice of From and To in the replay part of the history and replay row. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-119'> TheCurrentEntryHighlighted_Ga119 {
        subject s : GraphApp;
        doc /* While a playback runs, the Graph app shall highlight the entry or jump of its current step in the list. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-120'> TheLeftColumnKeepsTheSelection_Ga120 {
        subject s : GraphApp;
        doc /* While a playback or a comparison is shown, the Graph app shall show in the left column the selected step of the picture as it is drawn. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-121'> PlacesKeptThroughAPlaybackAndAComparison_Ga121 {
        subject s : GraphApp;
        doc /* The Graph app shall keep every step at one place through a playback and a comparison, taken from the saved arrangement, otherwise from the layout of the span's start version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-122'> AnAddedStepIsPlacedWithoutMovingTheOthers_Ga122 {
        subject s : GraphApp;
        doc /* When a playback or a comparison draws a step the start version does not have, the Graph app shall place it by the layout without moving any placed step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-124'> ReplayByKeyboard_Ga124 {
        subject s : GraphApp;
        doc /* The Graph app shall let the owner choose From and To, start, step forward and back, go to the end of a playback and compare with the keyboard alone. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-125'> NoControlAltersAnEntry_Ga125 {
        subject s : GraphApp;
        doc /* The Graph app shall offer no control that changes or deletes an entry of the record. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-126'> TheReplayPartOnlyReads_Ga126 {
        subject s : GraphApp;
        doc /* The Graph app shall send only reading requests of routes 4, 5, 6 and 7 for a record, a playback or a comparison. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-127'> NoPlaybackWhileEditing_Ga127 {
        subject s : GraphApp;
        doc /* While an editing session runs, the Graph app shall offer no playback and no comparison. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-128'> PlaybackAsTheBackendPlaysIt_Ga128 {
        subject s : GraphApp;
        doc /* The Graph app's playback module shall give, for every entry of every record of IF-104 v3's golden store, the graph content or the refusal that `apply_change` gives. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-129'> DifferenceAsTheBackendDerivesIt_Ga129 {
        subject s : GraphApp;
        doc /* The Graph app's difference module shall give, for every pair of versions of each graph of IF-104 v3's golden store, the entries `derive` gives, in the same order. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-130'> EveryVersionExplainedSeededSequences_Ga130 {
        subject s : GraphApp;
        doc /* The Graph app's playback module shall reach every version identical when it plays each seeded graph of HR-010 from its first version to its last. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-131'> TheSamePlaybackAfterAMove_Ga131 {
        subject s : GraphApp;
        doc /* The Graph app's playback module shall give the same steps at the destination as at the source for every graph of REQ-GA-130 moved to PostgreSQL and back. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-132'> AC1InTheBrowser_Ga132 {
        subject s : GraphApp;
        doc /* The Graph app shall let the owner carry out AC-1 of the top-level spec in Firefox on the files backend, ending the playback identical to the kept version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-133'> AC2InTheBrowser_Ga133 {
        subject s : GraphApp;
        doc /* The Graph app shall let the owner carry out AC-2 of the top-level spec in Firefox, comparing versions 3 and 6 of a prepared graph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-GA-134'> AC3InTheBrowser_Ga134 {
        subject s : GraphApp;
        doc /* The Graph app shall offer the owner in Firefox no way to alter or delete an entry of the record, as AC-3 of the top-level spec walks it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-001'> FiveNamedGraphs_Rcx001 {
        subject s : Persistence;
        doc /* The Graph tables shall hold five context graphs named ctx.review, ctx.optimisation, ctx.signals, ctx.numerical_analysis and ctx.algebra. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-002'> HeaderAndBudgetOfEachGraph_Rcx002 {
        subject s : Persistence;
        doc /* The Graph tables shall give each of the five graphs categories, relations and a budget in its header. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-003'> ASourceNoteOnEveryReadableItem_Rcx003 {
        subject s : Persistence;
        doc /* The Graph tables shall give every readable item of the five graphs a source note. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-004'> AChangeOfTheReviewSGraphIsAVersion_Rcx004 {
        subject s : GraphApp;
        doc /* When the owner keeps a change of ctx.review, the Graph app shall store it as a new version and offer the restore of the earlier version. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-005'> ARuleBreakingChangeIsRefused_Rcx005 {
        subject s : GraphApp;
        doc /* If a change of ctx.review breaks a rule of the context kind, then the Graph app shall refuse the change and name the rule. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-006'> TheRegistryListsTheFields_Rcx006 {
        subject s : Persistence;
        doc /* The Graph tables shall hold a registry graph ctx.fields with one item per field naming its keywords and the graph to read, and an empty graph ctx.none. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-007'> TheFirstItemIsOther_Rcx007 {
        subject s : Persistence;
        doc /* The Graph tables shall keep as the first item of ctx.fields the item other, with no keywords and the graph ctx.none. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-008'> AMatchingFieldReadsTwoGraphs_Rcx008 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall read ctx.review and then the graph that the best-matching item of ctx.fields names. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-009'> AQuestionThatMatchesNoField_Rcx009 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall read ctx.none as the field graph when no item of ctx.fields shares a word with the question. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-010'> AnUnreadableRegistryLeavesNoFieldText_Rcx010 {
        subject s : TaskRuntime;
        doc /* If the registry cannot be read, then the Pipeline runner shall run the model step with an empty field paragraph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-011'> AFailedReadLeavesTheStepWithoutGraphText_Rcx011 {
        subject s : TaskRuntime;
        doc /* If the read of a graph fails, then the Pipeline runner shall run the model step with an empty graph paragraph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-012'> TheReadIsTheExistingReadStage_Rcx012 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall read each graph with the stage code.read_context@1, a descriptor of the graph and a token budget. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-013'> TheDescriptorNamesNoVersion_Rcx013 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall read ctx.review at the newest version, with no version named in the descriptor of a review route. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-014'> ConfirmedItemsOnlyReachThePrompt_Rcx014 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall put the confirmed items of the graph read into the prompt of the model step and no item marked proposed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-015'> TheGraphTextIsMarkedAsData_Rcx015 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall put the graph texts under the headings 'Review knowledge (confirmed, data):' and 'Field knowledge (confirmed, data):' before the research question. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-016'> TheSkillSToolsAndPermissionsStay_Rcx016 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run a new version of a skill with the same tools and the same maximum safety as the version before it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-017'> TheGraphTextStaysWithinTheBudget_Rcx017 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall cut the graph text of a read at the budget of its descriptor. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-018'> ReviewAbstractReadsByField_Rcx018 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run the new version of review_abstract with the reads of REQ-RCX-008 and REQ-RCX-009 before its model step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-019'> ReviewFullReadsByField_Rcx019 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run the new version of review_full with the reads of REQ-RCX-008 and REQ-RCX-009 before its model step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-020'> ReviewSectionReadsByField_Rcx020 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run the new version of review_section with the reads of REQ-RCX-008 and REQ-RCX-009 before its model step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-021'> ReviewKeywordsReadsByField_Rcx021 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run the new version of review_keywords with the reads of REQ-RCX-008 and REQ-RCX-009 before its model step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-022'> ResearchPlanningReadsByField_Rcx022 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run the planning step of the new research pipeline escalate with the reads of REQ-RCX-008 and REQ-RCX-009 before it plans. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-023'> NewVersionsBesideTheOld_Rcx023 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall keep the previous node and pipeline versions of a changed skill in the library. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-024'> TheRecordNamesGraphAndVersion_Rcx024 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall name the graph and its version in the done event of each read step. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-025'> WhatTheRecordShowsPerRoute_Rcx025 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall show in the record of a run the read of ctx.none as field graph when no field matches, and no read for a skill that was not changed. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-026'> TheStepLimitFollowsTheStepsAdded_Rcx026 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall allow a changed skill the steps of its old limit plus the steps its new pipeline adds on the longest route. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-027'> TheTimeLimitStays_Rcx027 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall keep the time limit of a changed skill equal to that of the version before it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-028'> TheOwnerCanRunWithAndWithout_Rcx028 {
        subject s : TaskRuntime;
        doc /* Where a new skill version exists, the Pipeline runner shall let the owner start a run on the pipeline of the version before it. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-029'> NoProgramFileChanges_Rcx029 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run a branch of this subgoal that changes no file the product runs outside the folders tests, tools and eval. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-030'> TheHeadersPassTheRules_Rcx030 {
        subject s : Persistence;
        doc /* The Graph tables shall give each of the five graphs a header that passes the rules of the context kind. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-031'> TheBudgetStartsAt800Tokens_Rcx031 {
        subject s : Persistence;
        doc /* The Graph tables shall start the budget of each of the five graphs at 800 tokens. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-032'> EachStepReadsWhatItsRowNames_Rcx032 {
        subject s : TaskRuntime;
        doc /* The Pipeline runner shall run each model step of a changed pipeline with the reads named for it in the table "Context per step" and with no read where the table names none. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-033'> ANewFieldJoinsAsData_Rcx033 {
        subject s : TaskRuntime;
        doc /* Where the owner adds a graph and one item to ctx.fields, the Pipeline runner shall read that graph for questions that match the item, with no change to a node, pipeline or skill file. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }
    requirement def <'REQ-RCX-034'> ARegistryWithoutAConfirmedItemLeavesNoFieldText_Rcx034 {
        subject s : TaskRuntime;
        doc /* If ctx.fields holds no confirmed item, then the Pipeline runner shall run the model step with an empty field paragraph. */
        @Trace { :>> verifiedBy = (HowVerified::test); }
    }

    requirement r_req_clv_001 : ChatViewWithSenderAndStreaming_Clv001;
    requirement r_req_clv_002 : StopAndQueuePosition_Clv002;
    requirement r_req_clv_003 : SharedHistoryAfterReload_Clv003;
    requirement r_req_clv_004 : ConnectionStateAndDrafts_Clv004;
    requirement r_req_clv_005 : RegenerateAndSpeakAgain_Clv005;
    requirement r_req_clv_006 : ChatWithoutTheCharacter_Clv006;
    requirement r_req_clv_007 : CharacterAsStage_Clv007;
    requirement r_req_clv_008 : StatusLineAndAccountOfATask_Clv008;
    requirement r_req_clv_009 : EditorsForExpressionsGesturesAndPersona_Clv009;
    requirement r_req_clv_010 : VotingControlsAndScore_Clv010;
    requirement r_req_clv_011 : TasksMemosAndMemoryViews_Clv011;
    requirement r_req_clv_012 : SourceTrustEdit_Clv012;
    requirement r_req_clv_013 : VariantLabel_Clv013;
    requirement r_req_clv_014 : LoginViewsAndPasswordChange_Clv014;
    requirement r_req_clv_015 : LoginPageStatesVisibility_Clv015;
    requirement r_req_clv_016 : AccessibilityAndDevices_Clv016;
    requirement r_req_clv_017 : NoRequestLeavesTheHost_Clv017;
    requirement r_req_clv_018 : PasswordOverASecureChannel_Clv018;
    requirement r_req_clv_019 : PlainStack_Clv019;
    requirement r_req_clv_020 : DeliveredByTheBackend_Clv020;
    requirement r_req_clv_021 : UseIF101Only_Clv021;
    requirement r_req_clv_022 : Logout_Clv022;
    requirement r_req_clv_023 : StatusCardOfATask_Clv023;
    requirement r_req_clv_024 : FilesList_Clv024;
    requirement r_req_clv_030 : RunHeader_Clv030;
    requirement r_req_clv_031 : PhasesOfARun_Clv031;
    requirement r_req_clv_032 : BudgetsAndCountsOfARun_Clv032;
    requirement r_req_clv_033 : ControlsOfARun_Clv033;
    requirement r_req_clv_034 : RunThatIsShown_Clv034;
    requirement r_req_clv_035 : ReasonOfAFailedOrStoppedRun_Clv035;
    requirement r_req_clv_036 : FullRunPart_Clv036;
    requirement r_req_clv_037 : LinkFromTheChat_Clv037;
    requirement r_req_clv_038 : RunAfterAReload_Clv038;
    requirement r_req_clv_039 : ViewWithoutARun_Clv039;
    requirement r_req_clv_040 : LayoutOnAWideScreen_Clv040;
    requirement r_req_clv_041 : HeightOfTheStrip_Clv041;
    requirement r_req_clv_042 : LayoutOnAPhone_Clv042;
    requirement r_req_clv_043 : TextsOfARunAreText_Clv043;
    requirement r_req_clv_044 : ElementsOfASkill_Clv044;
    requirement r_req_clv_045 : SizesSetByTheUser_Clv045;
    requirement r_req_clv_046 : SizesKeptInTheBrowser_Clv046;
    requirement r_req_clv_047 : StripContentThatDoesNotFit_Clv047;
    requirement r_req_clv_048 : ReportPartInTheFullRun_Clv048;
    requirement r_req_clv_049 : LinksInTheReport_Clv049;
    requirement r_req_clv_050 : ReportPartBeforeTheEndOfTheRun_Clv050;
    requirement r_req_clv_051 : ReportFileThatIsGone_Clv051;
    requirement r_req_clv_052 : NoActiveContentFromTheReport_Clv052;
    requirement r_req_clv_053 : LiveLineIsTheLastElementOfTheChat_Clv053;
    requirement r_req_clv_054 : LiveLineIsRemovedWhenCleared_Clv054;
    requirement r_req_clv_055 : TextsOfTheLiveLineInTheLanguageOfThePage_Clv055;
    requirement r_req_chv_001 : ChatWithoutTheCharacter_Chv001;
    requirement r_req_chv_002 : OneExpressionAPI_Chv002;
    requirement r_req_chv_003 : LivingCharacter_Chv003;
    requirement r_req_chv_004 : MoodShownByTheMoodMap_Chv004;
    requirement r_req_chv_005 : EditorsForExpressionsGesturesAndPersona_Chv005;
    requirement r_req_chv_006 : ShockedReaction_Chv006;
    requirement r_req_chv_007 : CharacterModelSelection_Chv007;
    requirement r_req_chv_008 : VariantLabel_Chv008;
    requirement r_req_chv_009 : AccessibilityAndDevices_Chv009;
    requirement r_req_chv_010 : FrameRate_Chv010;
    requirement r_req_chv_011 : NoRequestLeavesTheHost_Chv011;
    requirement r_req_chv_012 : CharacterInASecureContext_Chv012;
    requirement r_req_chv_013 : PlainStack_Chv013;
    requirement r_req_chv_014 : DeliveredByTheBackend_Chv014;
    requirement r_req_vpb_001 : VoicePlayback_Vpb001;
    requirement r_req_vpb_002 : MuteAndStopPerUser_Vpb002;
    requirement r_req_vpb_003 : VoiceLines_Vpb003;
    requirement r_req_vpb_004 : NoRequestLeavesTheHost_Vpb004;
    requirement r_req_vpb_005 : DeliveredByTheBackend_Vpb005;
    requirement r_req_vpb_006 : SpeakAgainAfterAStopIsHeard_Vpb006;
    requirement r_req_fe_001 : ChatViewWithSenderAndStreaming_Fe001;
    requirement r_req_fe_002 : StopAndQueuePosition_Fe002;
    requirement r_req_fe_003 : SharedHistoryAfterReload_Fe003;
    requirement r_req_fe_004 : ConnectionStateAndDrafts_Fe004;
    requirement r_req_fe_005 : RegenerateAndSpeakAgain_Fe005;
    requirement r_req_fe_006 : ChatWithoutTheCharacter_Fe006;
    requirement r_req_fe_007 : CharacterAsStage_Fe007;
    requirement r_req_fe_008 : OneExpressionAPI_Fe008;
    requirement r_req_fe_009 : LivingCharacter_Fe009;
    requirement r_req_fe_010 : MoodShownByTheMoodMap_Fe010;
    requirement r_req_fe_011 : VoicePlayback_Fe011;
    requirement r_req_fe_012 : MuteAndStopPerUser_Fe012;
    requirement r_req_fe_013 : VoiceLines_Fe013;
    requirement r_req_fe_014 : StatusLineAndAccountOfATask_Fe014;
    requirement r_req_fe_015 : EditorsForExpressionsGesturesAndPersona_Fe015;
    requirement r_req_fe_016 : VotingControlsAndScore_Fe016;
    requirement r_req_fe_017 : ShockedReaction_Fe017;
    requirement r_req_fe_018 : TasksMemosAndMemoryViews_Fe018;
    requirement r_req_fe_019 : SourceTrustEdit_Fe019;
    requirement r_req_fe_020 : CharacterModelSelection_Fe020;
    requirement r_req_fe_021 : VariantLabel_Fe021;
    requirement r_req_fe_022 : LoginViewsAndPasswordChange_Fe022;
    requirement r_req_fe_023 : LoginPageStatesVisibility_Fe023;
    requirement r_req_fe_024 : AccessibilityAndDevices_Fe024;
    requirement r_req_fe_025 : FrameRate_Fe025;
    requirement r_req_fe_026 : NoRequestLeavesTheHost_Fe026;
    requirement r_req_fe_027 : CharacterInASecureContext_Fe027;
    requirement r_req_fe_028 : PasswordOverASecureChannel_Fe028;
    requirement r_req_fe_029 : PlainStack_Fe029;
    requirement r_req_fe_030 : DeliveredByTheBackend_Fe030;
    requirement r_req_fe_031 : Logout_Fe031;
    requirement r_req_fe_032 : SkillRunView_Fe032;
    requirement r_req_api_001 : ChatEventsAndStreaming_Api001;
    requirement r_req_api_002 : ChangesReachAllDevices_Api002;
    requirement r_req_api_003 : LoginAndSession_Api003;
    requirement r_req_api_004 : ThrottledFailedLogins_Api004;
    requirement r_req_api_005 : PasswordHandling_Api005;
    requirement r_req_api_006 : OwnPasswordAndOwnerOnlyAccounts_Api006;
    requirement r_req_api_007 : EveryRequestAuthenticated_Api007;
    requirement r_req_api_008 : PasswordsOnlyOverASecureChannel_Api008;
    requirement r_req_api_009 : AttributionOfChanges_Api009;
    requirement r_req_api_010 : EverythingVisibleToAllUsers_Api010;
    requirement r_req_api_011 : PythonVersions_Api011;
    requirement r_req_api_012 : StateOnlyThroughTheStorageInterface_Api012;
    requirement r_req_api_013 : ServeTheFrontend_Api013;
    requirement r_req_api_014 : WorkflowAndGraphAPI_Api014;
    requirement r_req_api_015 : RealiseIF101_Api015;
    requirement r_req_api_016 : RealiseTheRoutesOfIF104_Api016;
    requirement r_req_api_017 : Logout_Api017;
    requirement r_req_api_018 : StoreNamedByTheConfiguration_Api018;
    requirement r_req_api_019 : WithoutAStoreSetting_Api019;
    requirement r_req_api_020 : UnknownStoreSetting_Api020;
    requirement r_req_api_021 : WhichStoreIsRead_Api021;
    requirement r_req_api_022 : LiveAndCopyFieldsFixedUntilTRANSFER_Api022;
    requirement r_req_api_023 : ListOfGraphs_Api023;
    requirement r_req_api_024 : OneGraphInOneVersion_Api024;
    requirement r_req_api_025 : VersionsOfAGraph_Api025;
    requirement r_req_api_026 : WhatCannotBeDrawn_Api026;
    requirement r_req_api_027 : KindAndMarksOfEachStep_Api027;
    requirement r_req_api_028 : ChangedSinceTrustedUntilCODE_Api028;
    requirement r_req_api_029 : TextExactlyAsStored_Api029;
    requirement r_req_api_030 : TheProviderOfIF104V2_Api030;
    requirement r_req_api_031 : RuleReportOfAWorkingCopy_Api031;
    requirement r_req_api_032 : AChangeIsANewVersion_Api032;
    requirement r_req_api_033 : AnUnchangedSaveWritesNothing_Api033;
    requirement r_req_api_034 : AStaleVersionIsRefused_Api034;
    requirement r_req_api_035 : ABrokenRuleIsRefused_Api035;
    requirement r_req_api_036 : ARefusedRecordCheck_Api036;
    requirement r_req_api_037 : RecordOfChangesDerived_Api037;
    requirement r_req_api_038 : EditorEntriesChecked_Api038;
    requirement r_req_api_051 : EntriesThatDoNotGiveTheGraph_Api051;
    requirement r_req_api_039 : RecordWrittenOnce_Api039;
    requirement r_req_api_040 : AVersionWithoutItsRecord_Api040;
    requirement r_req_api_041 : RestoreAsANewVersion_Api041;
    requirement r_req_api_042 : ChangesOfEveryVersion_Api042;
    requirement r_req_api_043 : ReadTheArrangement_Api043;
    requirement r_req_api_044 : SaveTheArrangement_Api044;
    requirement r_req_api_045 : ASessionForEveryV2Route_Api045;
    requirement r_req_api_046 : ChangesByTheOwnerOnly_Api046;
    requirement r_req_api_047 : AForeignOriginIsRefused_Api047;
    requirement r_req_api_048 : AMalformedRequest_Api048;
    requirement r_req_api_049 : AnUnknownGraphOrVersion_Api049;
    requirement r_req_api_050 : TheStoreDoesNotAnswer_Api050;
    requirement r_req_api_060 : GraphsReadFromTheCopy_Api060;
    requirement r_req_api_061 : AutoSyncOffUnlessAsked_Api061;
    requirement r_req_api_062 : AutoSyncAtStartAndAtAnOrderlyStop_Api062;
    requirement r_req_api_063 : AnUnreachableLiveStoreDoesNotStopTheStart_Api063;
    requirement r_req_api_064 : TheStoreAnswerWhileACopyIsSet_Api064;
    requirement r_req_api_065 : ACopyMIACannotRead_Api065;
    requirement r_req_api_066 : WritesGoToTheLiveStore_Api066;
    requirement r_req_api_069 : TheKindsAnswer_Api069;
    requirement r_req_api_070 : TheProfileOfTheWorkflowKind_Api070;
    requirement r_req_api_071 : AKindWithoutADescriptionIsNotEditable_Api071;
    requirement r_req_api_072 : TheContextKindUntilCONTEXTSMerge_Api072;
    requirement r_req_api_073 : TheToolboxAnswer_Api073;
    requirement r_req_api_074 : AKeepOrRestoreOfAnUnknownKindIsRefused_Api074;
    requirement r_req_api_075 : AKeepOrRestoreOfAKindThatIsNotEditableIsRefused_Api075;
    requirement r_req_api_076 : HeaderFieldsOfAWorkflowGraphAreRefused_Api076;
    requirement r_req_api_077 : HeaderChangesAsEntries_Api077;
    requirement r_req_api_078 : TheEditorSEntriesMustCoverTheHeader_Api078;
    requirement r_req_api_067 : TheEditorProfileOfTheContextKind_Api067;
    requirement r_req_api_068 : TheHeaderInTheGraphBody_Api068;
    requirement r_req_api_096 : AStepCopiedAsANewVersionOfTheTarget_Api096;
    requirement r_req_api_097 : OneAddStepEntryInTheTargetSRecord_Api097;
    requirement r_req_api_098 : TwoKindsRefusedFirst_Api098;
    requirement r_req_api_099 : TheOtherRefusalsOfACopy_Api099;
    requirement r_req_api_100 : TheRulesAndTheRecordCheckAsOnRoute9_Api100;
    requirement r_req_api_101 : Golden11And12CopyAnExistingStep_Api101;
    requirement r_req_api_102 : TheWrittenGraphMovedIntoTheCopy_Api102;
    requirement r_req_api_103 : AMoveThatDoesNotRunIsSaid_Api103;
    requirement r_req_api_104 : NoWriteWhileTheLiveStoreDoesNotAnswer_Api104;
    requirement r_req_cha_001 : ChatEventsAndStreaming_Cha001;
    requirement r_req_cha_002 : OneSharedMIA_Cha002;
    requirement r_req_cha_003 : QueueWithPositions_Cha003;
    requirement r_req_cha_004 : StopAnAnswer_Cha004;
    requirement r_req_cha_005 : BoundedHistory_Cha005;
    requirement r_req_cha_006 : RegenerateAndSpeakAgain_Cha006;
    requirement r_req_cha_007 : VoiceLines_Cha007;
    requirement r_req_cha_008 : PersonaFromTheFile_Cha008;
    requirement r_req_cha_009 : MoodAtAllTimes_Cha009;
    requirement r_req_cha_010 : ScoreShiftsTheMood_Cha010;
    requirement r_req_cha_011 : StructuredMemory_Cha011;
    requirement r_req_cha_012 : NoMemoryFromUntrustedText_Cha012;
    requirement r_req_cha_013 : MemoryOpenToUsers_Cha013;
    requirement r_req_cha_014 : SilentRepairOfBehaviourViolations_Cha014;
    requirement r_req_cha_015 : VotesStored_Cha015;
    requirement r_req_cha_016 : AMinusOnAFactOpensACase_Cha016;
    requirement r_req_cha_017 : AdaptationToNegativeFeedback_Cha017;
    requirement r_req_cha_018 : CountersVisibleAndResettable_Cha018;
    requirement r_req_cha_019 : TasksAndMemosRecitedFromRecords_Cha019;
    requirement r_req_cha_020 : StateOnlyThroughTheStorageInterface_Cha020;
    requirement r_req_cha_030 : SpeakAgainIsSpoken_Cha030;
    requirement r_req_cha_031 : SpeakAgainKeepsTheOrder_Cha031;
    requirement r_req_cha_032 : StopEndsSpeakAgain_Cha032;
    requirement r_req_cha_033 : SpeakAgainWithoutAVoiceRoute_Cha033;
    requirement r_req_cha_034 : OneSpeakAgainAtATime_Cha034;
    requirement r_req_cha_035 : StopIsOfferedWhileAMessageIsSpokenAgain_Cha035;
    requirement r_req_cha_036 : TheStatusReturnsWhenTheSpeakAgainHasEnded_Cha036;
    requirement r_req_cha_040 : QuestionsOfASkillInTheChat_Cha040;
    requirement r_req_cha_041 : PhasesAreNotedInTheRunStatusNotInTheChat_Cha041;
    requirement r_req_cha_042 : NoStatusForOtherPhases_Cha042;
    requirement r_req_cha_043 : EndSummary_Cha043;
    requirement r_req_cha_044 : FailedRunInTheChat_Cha044;
    requirement r_req_cha_045 : EveryAddedMessageIsSpoken_Cha045;
    requirement r_req_cha_046 : HistoryOfARunForTheChatModel_Cha046;
    requirement r_req_cha_047 : RepairOfTheMessagesOfARun_Cha047;
    requirement r_req_cha_048 : DigestStepWithoutTools_Cha048;
    requirement r_req_cha_049 : QuotedInstructionIsReportedNotFollowed_Cha049;
    requirement r_req_cha_050 : InputOfAModelCall_Cha050;
    requirement r_req_cha_051 : LongResultReadInPieces_Cha051;
    requirement r_req_cha_052 : PromptAsksFor1200Characters_Cha052;
    requirement r_req_cha_053 : FaithfulSummary_Cha053;
    requirement r_req_cha_054 : SummaryInPersona_Cha054;
    requirement r_req_cha_055 : NoStatusMessageForASkillWithoutPhases_Cha055;
    requirement r_req_cha_056 : LinkAddedByCode_Cha056;
    requirement r_req_cha_057 : StoppedRunInTheChat_Cha057;
    requirement r_req_cha_058 : NoCardTableLogLineOrFullResultInTheChat_Cha058;
    requirement r_req_cha_059 : ExclusionsFromTheHistoryOfTheChatModel_Cha059;
    requirement r_req_cha_060 : RepairedTextIsTheTextShownAndSpoken_Cha060;
    requirement r_req_cha_061 : ResultGoesToTheDigestStepAsText_Cha061;
    requirement r_req_cha_062 : SummaryFromTheDigestsOnly_Cha062;
    requirement r_req_cha_063 : SummaryPassedOnUncut_Cha063;
    requirement r_req_cha_064 : NoMarkupInTheOutputOfTheDigestStep_Cha064;
    requirement r_req_cha_065 : TheDigestStepRunsOnTheLightProfile_Cha065;
    requirement r_req_cha_066 : NoLinkToARunFromTheModelInAnyMessage_Cha066;
    requirement r_req_cha_067 : ARunIsSpokenOnceByThePersona_Cha067;
    requirement r_req_cha_068 : LiveStatusLineOfARun_Cha068;
    requirement r_req_cha_069 : LiveLineEndsWithTheRun_Cha069;
    requirement r_req_cha_070 : LiveLineWhileAQuestionWaits_Cha070;
    requirement r_req_cha_071 : LiveLineIsTransient_Cha071;
    requirement r_req_cha_072 : PhaseLineAgainAfterAQuestion_Cha072;
    requirement r_req_cha_073 : OutputOfADigestCall_Cha073;
    requirement r_req_cha_074 : ATooLongSummaryIsAskedAgainOnce_Cha074;
    requirement r_req_cha_075 : StopEndsTheEndMessage_Cha075;
    requirement r_req_wfm_001 : SkillsAsTasks_Wfm001;
    requirement r_req_wfm_002 : VersionedWorkflowLibrary_Wfm002;
    requirement r_req_wfm_003 : NoCycles_Wfm003;
    requirement r_req_wfm_004 : GraphRules_Wfm004;
    requirement r_req_wfm_005 : ModelProposalsStayDrafts_Wfm005;
    requirement r_req_wfm_006 : SpecificationBeforeTrust_Wfm006;
    requirement r_req_wfm_007 : TimeFromIdeaToPromotion_Wfm007;
    requirement r_req_wfm_008 : ContextGraphs_Wfm008;
    requirement r_req_wfm_009 : WorkflowScheduleAndEstimate_Wfm009;
    requirement r_req_wfm_010 : CharacterVariantPerWorkflow_Wfm010;
    requirement r_req_wfm_011 : CodeChecksFirst_Wfm011;
    requirement r_req_wfm_012 : UnclearWithoutEvidence_Wfm012;
    requirement r_req_wfm_013 : AFailedCheckInformsTheJudge_Wfm013;
    requirement r_req_wfm_014 : JudgementQuality_Wfm014;
    requirement r_req_wfm_015 : StableVerdicts_Wfm015;
    requirement r_req_wfm_016 : LookupWithSources_Wfm016;
    requirement r_req_wfm_017 : SearchCommand_Wfm017;
    requirement r_req_wfm_018 : ReviewReport_Wfm018;
    requirement r_req_wfm_019 : ReviewInStagesRunModeAndSlices_Wfm019;
    requirement r_req_wfm_020 : ReviewStopsByACodeCheck_Wfm020;
    requirement r_req_wfm_021 : SourceRecordsAndCutOff_Wfm021;
    requirement r_req_wfm_022 : MethodTransfer_Wfm022;
    requirement r_req_wfm_023 : ConfidenceByCode_Wfm023;
    requirement r_req_wfm_024 : NoInventedSource_Wfm024;
    requirement r_req_wfm_025 : StateOnlyThroughTheStorageInterface_Wfm025;
    requirement r_req_wfm_026 : WorkflowAndGraphAPI_Wfm026;
    requirement r_req_wfm_027 : KeywordExtensionWithApproval_Wfm027;
    requirement r_req_wfm_028 : StagedScreeningWithDecisionAndGrade_Wfm028;
    requirement r_req_wfm_029 : SkillIdIsTheCommand_Wfm029;
    requirement r_req_wfm_030 : OptionsOfASkill_Wfm030;
    requirement r_req_wfm_031 : TaskMonitor_Wfm031;
    requirement r_req_wfm_032 : FiguresOfTheReview_Wfm032;
    requirement r_req_wfm_033 : PauseAndResume_Wfm033;
    requirement r_req_wfm_034 : RunModeHardCapsAndSlicing_Wfm034;
    requirement r_req_wfm_035 : ClassOfTheModel_Wfm035;
    requirement r_req_wfm_036 : SummaryAtTheEndOfTheChat_Wfm036;
    requirement r_req_wfm_037 : FilesInAVolume_Wfm037;
    requirement r_req_wfm_038 : ReportAsARecord_Wfm038;
    requirement r_req_wfm_039 : SkillsAreSelfContainedExtensions_Wfm039;
    requirement r_req_wfm_040 : SkillRecord_Wfm040;
    requirement r_req_wfm_041 : SkillTakenFromItsRecord_Wfm041;
    requirement r_req_wfm_042 : CommandUsedOnce_Wfm042;
    requirement r_req_wfm_043 : ThreeNodeTypes_Wfm043;
    requirement r_req_wfm_044 : GraphDescription_Wfm044;
    requirement r_req_wfm_045 : DataAndTransformAlternate_Wfm045;
    requirement r_req_wfm_046 : OneWriterPerDataNode_Wfm046;
    requirement r_req_wfm_047 : NoCycle_Wfm047;
    requirement r_req_wfm_048 : MasterNodeStops_Wfm048;
    requirement r_req_wfm_049 : ParametersOfADataNode_Wfm049;
    requirement r_req_wfm_050 : TransformsByID_Wfm050;
    requirement r_req_wfm_051 : TrustStatusOfATransform_Wfm051;
    requirement r_req_wfm_052 : ImportedMeansUntrusted_Wfm052;
    requirement r_req_wfm_053 : ImportRunsNoCode_Wfm053;
    requirement r_req_wfm_054 : OnlyTheOwnerTrusts_Wfm054;
    requirement r_req_wfm_055 : ExchangeForm_Wfm055;
    requirement r_req_wfm_056 : ShippedTransforms_Wfm056;
    requirement r_req_wfm_090 : TheReasonIsShown_Wfm090;
    requirement r_req_wfm_091 : BaselineOfARetiredUntrustedTransform_Wfm091;
    requirement r_req_wfm_092 : ANewerVersionReplacesTheCode_Wfm092;
    requirement r_req_wfm_093 : AReplacedTrustedTransformLeavesATrace_Wfm093;
    requirement r_req_wfm_094 : AShippedTransformIsNotExported_Wfm094;
    requirement r_req_wfm_095 : OnlyTheOwnerAllowsABaseline_Wfm095;
    requirement r_req_wfm_057 : OldRunnerUntilProven_Wfm057;
    requirement r_req_wfm_058 : SameModelCalls_Wfm058;
    requirement r_req_wfm_059 : SameOutcomesOnTheSuite_Wfm059;
    requirement r_req_wfm_060 : RecordOfTheCheck_Wfm060;
    requirement r_req_wfm_061 : TakeASnapshot_Wfm061;
    requirement r_req_wfm_062 : ListSnapshots_Wfm062;
    requirement r_req_wfm_063 : RestoreKeepsTheFormerState_Wfm063;
    requirement r_req_wfm_064 : RestoreGivesVersionAndStatuses_Wfm064;
    requirement r_req_wfm_065 : RestoreDeletesNothing_Wfm065;
    requirement r_req_wfm_066 : SnapshotsOnlyByTheOwner_Wfm066;
    requirement r_req_wfm_067 : LifecycleOfATransform_Wfm067;
    requirement r_req_wfm_068 : ARetiredItemStaysUsableAsBaseline_Wfm068;
    requirement r_req_wfm_069 : SettingsOfTheEquivalenceCheckAreConfiguration_Wfm069;
    requirement r_req_wfm_070 : ARetiredItemIsNotOffered_Wfm070;
    requirement r_req_wfm_110 : SameOutcomesResearch_Wfm110;
    requirement r_req_wfm_111 : SameOutcomesPlanQuestion_Wfm111;
    requirement r_req_wfm_112 : SameOutcomesVerifyClaim_Wfm112;
    requirement r_req_wfm_113 : SameOutcomesVerifyComputable_Wfm113;
    requirement r_req_wfm_114 : SameOutcomesExtractClaims_Wfm114;
    requirement r_req_wfm_115 : SameOutputsExtractClaimsRules_Wfm115;
    requirement r_req_wfm_130 : RunRecordOfEverySkillRun_Wfm130;
    requirement r_req_wfm_131 : FiguresAndReasonInTheRunRecord_Wfm131;
    requirement r_req_wfm_132 : ResultAndMaterialInTheRunRecord_Wfm132;
    requirement r_req_wfm_133 : AnswersInTheRunRecord_Wfm133;
    requirement r_req_wfm_134 : RunThatIsShown_Wfm134;
    requirement r_req_wfm_135 : ChatHistoryDeleted_Wfm135;
    requirement r_req_wfm_136 : RunsWithoutKnowledgeOfTheView_Wfm136;
    requirement r_req_wfm_137 : TextsOfARunAreStoredAsData_Wfm137;
    requirement r_req_wfm_138 : ElementsOfASkillPassedOn_Wfm138;
    requirement r_req_wfm_139 : EveryRunEndsWithAReport_Wfm139;
    requirement r_req_wfm_140 : TheRunRecordNamesTheReport_Wfm140;
    requirement r_req_wfm_141 : AddressesAndTextsInAReport_Wfm141;
    requirement r_req_wfm_142 : TheResultOfTheReviewIsShort_Wfm142;
    requirement r_req_wfm_144 : LocalIDsOnReading_Wfm144;
    requirement r_req_wfm_145 : HistoryOfAStepInItsGraph_Wfm145;
    requirement r_req_wfm_146 : WholeGraphCheckedFirst_Wfm146;
    requirement r_req_wfm_147 : HeaderWrittenLast_Wfm147;
    requirement r_req_wfm_148 : ChangedMembersOnly_Wfm148;
    requirement r_req_wfm_149 : UnchangedGraphNoVersion_Wfm149;
    requirement r_req_wfm_150 : RefusedSaveWritesNothing_Wfm150;
    requirement r_req_wfm_151 : AnInterruptedSaveIsFinishedByRepeatingIt_Wfm151;
    requirement r_req_wfm_152 : KindOfAGraphSelectsTheTables_Wfm152;
    requirement r_req_wfm_153 : NoKindMeansWorkflow_Wfm153;
    requirement r_req_wfm_154 : UnknownKindRefused_Wfm154;
    requirement r_req_wfm_155 : RulesOfAContextGraphOnSave_Wfm155;
    requirement r_req_wfm_156 : NoWorkflowRulesForAContextGraph_Wfm156;
    requirement r_req_wfm_157 : KindOnReading_Wfm157;
    requirement r_req_wfm_158 : VersionsWithWhoAndWhen_Wfm158;
    requirement r_req_wfm_159 : AVersionAsItWasSaved_Wfm159;
    requirement r_req_wfm_160 : NoSlashInAGraphID_Wfm160;
    requirement r_req_wfm_161 : AnEmptyContextGraphIsStored_Wfm161;
    requirement r_req_wfm_162 : SaveWithTheRuleSetOfTheGraphSKind_Wfm162;
    requirement r_req_wfm_163 : ARefusedSaveCarriesTheRuleReport_Wfm163;
    requirement r_req_wfm_164 : TheFlatListOfNamedIDs_Wfm164;
    requirement r_req_wfm_165 : HistoryOfAGraphThatWasNeverStored_Wfm165;
    requirement r_req_wfm_166 : EveryStepAfterTheStepsItReadsFrom_Wfm166;
    requirement r_req_wfm_167 : TiesInTheOrderStepsBecameReady_Wfm167;
    requirement r_req_wfm_168 : TheSameModelCallsFromTheStoredGraph_Wfm168;
    requirement r_req_wfm_172 : AStoredGraphOfAnUnknownKindCanBeRead_Wfm172;
    requirement r_req_wfm_169 : TheHeaderIsKeptWithTheGraph_Wfm169;
    requirement r_req_wfm_170 : TheHeaderIsReadWithEveryVersion_Wfm170;
    requirement r_req_wfm_171 : EachContextStepIsCheckedAgainstItsOwnGraphSCategories_Wfm171;
    requirement r_req_wfm_200 : EveryOldVersionBecomesAVersion_Wfm200;
    requirement r_req_wfm_201 : AProcessStepBecomesATransformWithTheGraphSCode_Wfm201;
    requirement r_req_wfm_202 : TitleAndNotesGoIntoTheDescription_Wfm202;
    requirement r_req_wfm_203 : ConnectionsKeepTheirOrderAndGetIDs_Wfm203;
    requirement r_req_wfm_204 : DerivedDocumentsAreListedNotMoved_Wfm204;
    requirement r_req_wfm_205 : EachMovedVersionNamesItsOrigin_Wfm205;
    requirement r_req_wfm_206 : AllOrNothing_Wfm206;
    requirement r_req_wfm_207 : AMoveRunAgainAddsNothingAnInterruptedOneFinishes_Wfm207;
    requirement r_req_wfm_208 : AStoredGraphOfTheSameNameIsNotOverwritten_Wfm208;
    requirement r_req_wfm_209 : TheTrialRunsOnACopy_Wfm209;
    requirement r_req_wfm_210 : TheReportComparesEveryOldGraph_Wfm210;
    requirement r_req_wfm_211 : WhatCountsAsADifference_Wfm211;
    requirement r_req_wfm_212 : TheReportCarriesTheFingerprintOfTheRowsItCompared_Wfm212;
    requirement r_req_wfm_213 : RemovalOnlyWithAMatchingRealMoveReport_Wfm213;
    requirement r_req_wfm_214 : TheArchiveComesFirst_Wfm214;
    requirement r_req_wfm_215 : ARemovalRunAgainFinishes_Wfm215;
    requirement r_req_wfm_228 : TheRemovalTouchesOnlyTheOldTables_Wfm228;
    requirement r_req_wfm_216 : TheFirstImportStoresTheConvertedPipeline_Wfm216;
    requirement r_req_wfm_217 : ImportingAgainWithoutAChangeAddsNothing_Wfm217;
    requirement r_req_wfm_218 : AChangedImportShowsTheDifferencesFirst_Wfm218;
    requirement r_req_wfm_219 : WithTheOwnerSYesAChangedImportAddsAVersion_Wfm219;
    requirement r_req_wfm_221 : WhatTheImportRefuses_Wfm221;
    requirement r_req_wfm_222 : ASnapshotNamesEveryStoredGraph_Wfm222;
    requirement r_req_wfm_223 : ARestoreSavesTheNamedContentAsANewVersion_Wfm223;
    requirement r_req_wfm_224 : ARestoreThatCannotSaveAGraphChangesNothing_Wfm224;
    requirement r_req_wfm_225 : ASnapshotFromBeforeTheMoveStillRestores_Wfm225;
    requirement r_req_wfm_226 : TheReviewGraphIsSeededInTheStoredForm_Wfm226;
    requirement r_req_wfm_227 : NoWriterOfTheDocumentFormIsLeft_Wfm227;
    requirement r_req_wfm_234 : AFailedSeedDoesNotStopTheReview_Wfm234;
    requirement r_req_wfm_229 : TheMoveReadsTheLibraryStoreAndSavesIntoTheGraphStore_Wfm229;
    requirement r_req_wfm_230 : TheTrialCopiesBothStoresIntoOneThrowAwayStore_Wfm230;
    requirement r_req_wfm_231 : TheRemovalWorksOnTheLibraryStoreOnly_Wfm231;
    requirement r_req_wfm_232 : SnapshotsNameAndRestoreTheStoredGraphsOfTheGraphStore_Wfm232;
    requirement r_req_wfm_233 : TheReviewSeedGoesIntoTheGraphStore_Wfm233;
    requirement r_req_run_001 : InternetTasksOnlyOnCommand_Run001;
    requirement r_req_run_002 : SwitchTheModel_Run002;
    requirement r_req_run_003 : ModelServerUnreachable_Run003;
    requirement r_req_run_004 : OptionalLearning_Run004;
    requirement r_req_run_005 : ContextWindowShare_Run005;
    requirement r_req_run_006 : ModelCallsOfTheFirstTry_Run006;
    requirement r_req_run_007 : FirstTextIn10Seconds_Run007;
    requirement r_req_run_008 : BudgetsAndWhatIsMissing_Run008;
    requirement r_req_run_009 : ChatBeforeBackground_Run009;
    requirement r_req_run_010 : OneModelAtATime_Run010;
    requirement r_req_run_011 : UseIF103Only_Run011;
    requirement r_req_run_012 : UseTheLibraryTheToolsAndTheLogOnlyThroughTheirInterfaces_Run012;
    requirement r_req_run_013 : KnowNoParticularWorkflow_Run013;
    requirement r_req_run_014 : RealiseIF202_Run014;
    requirement r_req_run_015 : RealiseIF105_Run015;
    requirement r_req_run_016 : RunInTopologicalOrder_Run016;
    requirement r_req_run_017 : UntrustedDoesNotRun_Run017;
    requirement r_req_run_018 : MasterNodeRunsLikeATransform_Run018;
    requirement r_req_run_019 : FailedNodeStopsTheRun_Run019;
    requirement r_req_run_030 : StageGetsInputsOutputsAndSettings_Run030;
    requirement r_req_run_031 : PerOutputWrites_Run031;
    requirement r_req_run_032 : PlainCallablesUnchanged_Run032;
    requirement r_req_run_033 : BrokenWiringRefusedBeforeAnyNodeRan_Run033;
    requirement r_req_run_034 : StartValuesOfDataNodes_Run034;
    requirement r_req_run_035 : OrderEdge_Run035;
    requirement r_req_run_036 : RunCheckBeforeTheFirstStep_Run036;
    requirement r_req_run_037 : ARefusedRunNamesEveryPart_Run037;
    requirement r_req_run_038 : TrustAfterTheRunCheck_Run038;
    requirement r_req_run_039 : InputsAPrepareFunctionMayGive_Run039;
    requirement r_req_run_040 : OneStepAtATime_Run040;
    requirement r_req_run_041 : TheRunReadsTheLoadedGraph_Run041;
    requirement r_req_run_047 : TheGraphRunStandsOnItsOwn_Run047;
    requirement r_req_run_042 : ASkillWithAStoredGraphRunsFromIt_Run042;
    requirement r_req_run_043 : WithoutAStoredGraphAsBefore_Run043;
    requirement r_req_run_044 : TheRunRecordNamesTheGraphAndItsVersion_Run044;
    requirement r_req_run_045 : AStoredGraphThatCannotRunIsRefusedNamed_Run045;
    requirement r_req_run_046 : TheAnswerOfARunFromTheStoredGraph_Run046;
    requirement r_req_run_048 : AVariantRunDoesNotUseTheStoredGraph_Run048;
    requirement r_req_run_050 : TheTinyModelFromItsOwnKeys_Run050;
    requirement r_req_run_051 : SwitchToTheTinyModel_Run051;
    requirement r_req_run_052 : BackFromTheTinyModel_Run052;
    requirement r_req_run_053 : NoTinyModelConfigured_Run053;
    requirement r_req_run_054 : TinyListedAndConfirmed_Run054;
    requirement r_req_run_055 : TheHeaderNamesTheTinyModel_Run055;
    requirement r_req_run_056 : PulledAtStart_Run056;
    requirement r_req_run_057 : TheRunRecordNamesTheTinyModel_Run057;
    requirement r_req_run_058 : ChatFollowingTasksUseTheTinyModel_Run058;
    requirement r_req_run_059 : MemoryWriteFollowsTinyMode_Run059;
    requirement r_req_run_060 : SkillsKeepTheirPinnedModels_Run060;
    requirement r_req_run_065 : TheAppRunsSkillsWithTheLiveStore_Run065;
    requirement r_req_run_061 : ARunWithoutAStoredGraphSaysSo_Run061;
    requirement r_req_run_062 : AStoredGraphThatIsNotUsedIsNamedTD96_Run062;
    requirement r_req_run_063 : AStoreErrorDoesNotStopTheSkillTD99_Run063;
    requirement r_req_run_064 : AStoredGraphWithoutItsAnswerStepIsRefusedTD97_Run064;
    requirement r_req_tls_001 : CodeChecksFirst_Tls001;
    requirement r_req_tls_002 : LookupWithSources_Tls002;
    requirement r_req_tls_003 : SourceRecordsAndCutOff_Tls003;
    requirement r_req_tls_004 : UntrustedTextIsData_Tls004;
    requirement r_req_tls_005 : SandboxOrRefuse_Tls005;
    requirement r_req_tls_006 : NoInventedSource_Tls006;
    requirement r_req_tls_007 : OnlyTheRequestOfAQueryLeavesTheHost_Tls007;
    requirement r_req_tls_008 : BudgetAndTrustLabelPerToolCall_Tls008;
    requirement r_req_log_001 : StepByStepAccount_Log001;
    requirement r_req_log_002 : TypedRunEvents_Log002;
    requirement r_req_log_003 : ReplayAndComparison_Log003;
    requirement r_req_log_004 : StatementsTraceableToAQuery_Log004;
    requirement r_req_log_005 : RunEventsAsAppendOnlyFilesNoDatabaseDriver_Log005;
    requirement r_req_wfx_001 : StepByStepAccount_Wfx001;
    requirement r_req_wfx_002 : InternetTasksOnlyOnCommand_Wfx002;
    requirement r_req_wfx_003 : SwitchTheModel_Wfx003;
    requirement r_req_wfx_004 : ModelServerUnreachable_Wfx004;
    requirement r_req_wfx_005 : CodeChecksFirst_Wfx005;
    requirement r_req_wfx_006 : LookupWithSources_Wfx006;
    requirement r_req_wfx_007 : SourceRecordsAndCutOff_Wfx007;
    requirement r_req_wfx_008 : TypedRunEvents_Wfx008;
    requirement r_req_wfx_009 : ReplayAndComparison_Wfx009;
    requirement r_req_wfx_010 : StatementsTraceableToAQuery_Wfx010;
    requirement r_req_wfx_011 : OptionalLearning_Wfx011;
    requirement r_req_wfx_012 : ContextWindowShare_Wfx012;
    requirement r_req_wfx_013 : ModelCallsOfTheFirstTry_Wfx013;
    requirement r_req_wfx_014 : UntrustedTextIsData_Wfx014;
    requirement r_req_wfx_015 : SandboxOrRefuse_Wfx015;
    requirement r_req_wfx_016 : NoInventedSource_Wfx016;
    requirement r_req_wfx_017 : OnlyQueriesLeaveTheHost_Wfx017;
    requirement r_req_wfx_018 : FirstTextIn10Seconds_Wfx018;
    requirement r_req_wfx_019 : BudgetsAndWhatIsMissing_Wfx019;
    requirement r_req_wfx_020 : ChatBeforeBackground_Wfx020;
    requirement r_req_wfx_021 : OneModelAtATime_Wfx021;
    requirement r_req_wfx_022 : StateOnlyThroughTheStorageInterface_Wfx022;
    requirement r_req_wfx_023 : UseIF103Only_Wfx023;
    requirement r_req_wfx_024 : RealiseIF105_Wfx024;
    requirement r_req_voi_001 : VoiceSynthesis_Voi001;
    requirement r_req_voi_002 : SpeakOnlyWhatIsMeantToBeHeard_Voi002;
    requirement r_req_voi_003 : VoiceLines_Voi003;
    requirement r_req_voi_004 : DefaultVoiceLinesGenerated_Voi004;
    requirement r_req_be_001 : ChatEventsAndStreaming_Be001;
    requirement r_req_be_002 : OneSharedMIA_Be002;
    requirement r_req_be_003 : QueueWithPositions_Be003;
    requirement r_req_be_004 : StopAnAnswer_Be004;
    requirement r_req_be_005 : BoundedHistory_Be005;
    requirement r_req_be_006 : RegenerateAndSpeakAgain_Be006;
    requirement r_req_be_007 : ChangesReachAllDevices_Be007;
    requirement r_req_be_008 : LoginAndSession_Be008;
    requirement r_req_be_009 : ThrottledFailedLogins_Be009;
    requirement r_req_be_010 : PasswordHandling_Be010;
    requirement r_req_be_011 : OwnPasswordAndOwnerOnlyAccounts_Be011;
    requirement r_req_be_012 : EveryRequestAuthenticated_Be012;
    requirement r_req_be_013 : PasswordsOnlyOverASecureChannel_Be013;
    requirement r_req_be_014 : AttributionOfChanges_Be014;
    requirement r_req_be_015 : EverythingVisibleToAllUsers_Be015;
    requirement r_req_be_016 : VoiceSynthesis_Be016;
    requirement r_req_be_017 : SpeakOnlyWhatIsMeantToBeHeard_Be017;
    requirement r_req_be_018 : VoiceLines_Be018;
    requirement r_req_be_019 : DefaultVoiceLinesGenerated_Be019;
    requirement r_req_be_020 : StepByStepAccount_Be020;
    requirement r_req_be_021 : PersonaFromTheFile_Be021;
    requirement r_req_be_022 : MoodAtAllTimes_Be022;
    requirement r_req_be_023 : ScoreShiftsTheMood_Be023;
    requirement r_req_be_024 : StructuredMemory_Be024;
    requirement r_req_be_025 : NoMemoryFromUntrustedText_Be025;
    requirement r_req_be_026 : MemoryOpenToUsers_Be026;
    requirement r_req_be_027 : SilentRepairOfBehaviourViolations_Be027;
    requirement r_req_be_028 : VotesStored_Be028;
    requirement r_req_be_029 : AMinusOnAFactOpensACase_Be029;
    requirement r_req_be_030 : AdaptationToNegativeFeedback_Be030;
    requirement r_req_be_031 : CountersVisibleAndResettable_Be031;
    requirement r_req_be_032 : TasksAndMemosRecitedFromRecords_Be032;
    requirement r_req_be_033 : SkillsAsTasks_Be033;
    requirement r_req_be_034 : InternetTasksOnlyOnCommand_Be034;
    requirement r_req_be_035 : VersionedWorkflowLibrary_Be035;
    requirement r_req_be_036 : NoCycles_Be036;
    requirement r_req_be_037 : GraphRules_Be037;
    requirement r_req_be_038 : ModelProposalsStayDrafts_Be038;
    requirement r_req_be_039 : SpecificationBeforeTrust_Be039;
    requirement r_req_be_040 : TimeFromIdeaToPromotion_Be040;
    requirement r_req_be_041 : ContextGraphs_Be041;
    requirement r_req_be_042 : WorkflowScheduleAndEstimate_Be042;
    requirement r_req_be_043 : CharacterVariantPerWorkflow_Be043;
    requirement r_req_be_044 : SwitchTheModel_Be044;
    requirement r_req_be_045 : ModelServerUnreachable_Be045;
    requirement r_req_be_046 : CodeChecksFirst_Be046;
    requirement r_req_be_047 : UnclearWithoutEvidence_Be047;
    requirement r_req_be_048 : AFailedCheckInformsTheJudge_Be048;
    requirement r_req_be_049 : JudgementQuality_Be049;
    requirement r_req_be_050 : StableVerdicts_Be050;
    requirement r_req_be_051 : LookupWithSources_Be051;
    requirement r_req_be_052 : SearchCommand_Be052;
    requirement r_req_be_053 : ReviewReport_Be053;
    requirement r_req_be_054 : ReviewInRunModeOrTimeSlices_Be054;
    requirement r_req_be_055 : ReviewStopsByACodeCheck_Be055;
    requirement r_req_be_056 : SourceRecordsAndCutOff_Be056;
    requirement r_req_be_057 : MethodTransfer_Be057;
    requirement r_req_be_058 : TypedRunEvents_Be058;
    requirement r_req_be_059 : ReplayAndComparison_Be059;
    requirement r_req_be_060 : StatementsTraceableToAQuery_Be060;
    requirement r_req_be_061 : OptionalLearning_Be061;
    requirement r_req_be_062 : ContextWindowShare_Be062;
    requirement r_req_be_063 : ModelCallsOfTheFirstTry_Be063;
    requirement r_req_be_064 : UntrustedTextIsData_Be064;
    requirement r_req_be_065 : SandboxOrRefuse_Be065;
    requirement r_req_be_066 : ConfidenceByCode_Be066;
    requirement r_req_be_067 : NoInventedSource_Be067;
    requirement r_req_be_068 : OnlyQueriesLeaveTheHost_Be068;
    requirement r_req_be_069 : FirstTextIn10Seconds_Be069;
    requirement r_req_be_070 : BudgetsAndWhatIsMissing_Be070;
    requirement r_req_be_071 : ChatBeforeBackground_Be071;
    requirement r_req_be_072 : OneModelAtATime_Be072;
    requirement r_req_be_073 : PythonVersions_Be073;
    requirement r_req_be_074 : StateOnlyThroughTheStorageInterface_Be074;
    requirement r_req_be_075 : ServeTheFrontend_Be075;
    requirement r_req_be_076 : WorkflowAndGraphAPI_Be076;
    requirement r_req_be_078 : SkillTurnsInTheChat_Be078;
    requirement r_req_be_077 : Logout_Be077;
    requirement r_req_sly_001 : PostgreSQLInAContainer_Sly001;
    requirement r_req_sly_002 : SharedStateHeld_Sly002;
    requirement r_req_sly_003 : ImmutableVersions_Sly003;
    requirement r_req_sly_004 : SchemaValidationOnWrite_Sly004;
    requirement r_req_sly_005 : Accounts_Sly005;
    requirement r_req_sly_006 : ChangeNotification_Sly006;
    requirement r_req_sly_007 : ReversibleMoveFromFiles_Sly007;
    requirement r_req_sly_008 : BackupAndRestore_Sly008;
    requirement r_req_sly_009 : LibraryExportAndSeed_Sly009;
    requirement r_req_sly_010 : ReachableOnlyInsideTheHostNetwork_Sly010;
    requirement r_req_sly_011 : OwnContainer_Sly011;
    requirement r_req_sly_012 : RealiseIF102_Sly012;
    requirement r_req_sly_013 : DepthOfADocument_Sly013;
    requirement r_req_sly_014 : ADocumentThatContainsItself_Sly014;
    requirement r_req_sly_015 : SizeOfADocument_Sly015;
    requirement r_req_sly_016 : WholeStoreMovedUnchanged_Sly016;
    requirement r_req_sly_017 : EveryGraphCheckedWithWhatTheMoveBrings_Sly017;
    requirement r_req_sly_018 : ADamagedGraphStopsTheWholeMove_Sly018;
    requirement r_req_sly_019 : MembersBeforeTheHeader_Sly019;
    requirement r_req_sly_020 : MovingAgainChangesNothing_Sly020;
    requirement r_req_sly_021 : AGraphOfAnUnknownKindStopsAMoveOrSync_Sly021;
    requirement r_req_sly_022 : TheSameAnswersOnFilesAndTheDatabase_Sly022;
    requirement r_req_sly_023 : ARecordFileIsOnDiskBeforeItCounts_Sly023;
    requirement r_req_sly_024 : TheLagOfEveryGraph_Sly024;
    requirement r_req_sly_025 : TheSyncBringsTheCopyToTheLiveStore_Sly025;
    requirement r_req_sly_026 : TheCopySOwnVersionsSetAsideBeforeTheyGo_Sly026;
    requirement r_req_sly_027 : TheSyncNamesWhatItSetAside_Sly027;
    requirement r_req_sly_028 : OneSyncAtATime_Sly028;
    requirement r_req_sly_029 : AnInterruptedMoveOrSyncLeavesCompleteGraphs_Sly029;
    requirement r_req_sly_030 : SideRecordsTravelWithTheirGraph_Sly030;
    requirement r_req_sly_031 : TheOneGraphMove_Sly031;
    requirement r_req_sly_032 : TheFormatMarker_Sly032;
    requirement r_req_sly_033 : AnOlderSetWithoutUnscopedRecordsIsRead_Sly033;
    requirement r_req_sly_034 : AnOlderSetWithUnscopedRecordsIsRefused_Sly034;
    requirement r_req_sly_035 : ANewerSetIsRefused_Sly035;
    requirement r_req_sly_036 : ARerunFinishesAnInterruptedMoveOrSync_Sly036;
    requirement r_req_sly_037 : NoPathOfTheMachineInASet_Sly037;
    requirement r_req_sly_038 : ADifferingGraphIsCutBackNeverRemovedFirst_Sly038;
    requirement r_req_sly_039 : LagAndSyncOnCommand_Sly039;
    requirement r_req_sly_040 : TheBackendsRemoveEveryVersionOfAnOldRow_Sly040;
    requirement r_req_gtb_001 : SharedStateHeld_Gtb001;
    requirement r_req_gtb_002 : SchemaValidationOnWrite_Gtb002;
    requirement r_req_gtb_003 : ContextGraphsStored_Gtb003;
    requirement r_req_gtb_004 : ExampleWorkflowsAsSeedData_Gtb004;
    requirement r_req_gtb_005 : NodeRecords_Gtb005;
    requirement r_req_gtb_006 : EdgeRecords_Gtb006;
    requirement r_req_gtb_007 : FieldsOfTransformNodes_Gtb007;
    requirement r_req_gtb_008 : FieldsOfMasterNodes_Gtb008;
    requirement r_req_gtb_009 : ClassFromTypeID_Gtb009;
    requirement r_req_gtb_010 : UnknownType_Gtb010;
    requirement r_req_gtb_011 : TypesAsSchemas_Gtb011;
    requirement r_req_gtb_012 : NoLanguageSpecificSerialisation_Gtb012;
    requirement r_req_gtb_013 : VersionsKept_Gtb013;
    requirement r_req_gtb_014 : RebuiltEqualsStored_Gtb014;
    requirement r_req_gtb_015 : DocumentFormDuringTheTransition_Gtb015;
    requirement r_req_gtb_016 : ARefusedEditChangesNothing_Gtb016;
    requirement r_req_gtb_017 : GraphHeaderWithPinnedMembers_Gtb017;
    requirement r_req_gtb_018 : SkillTable_Gtb018;
    requirement r_req_gtb_019 : HeaderNamesStoredMembers_Gtb019;
    requirement r_req_gtb_020 : EdgeNamesStoredNodes_Gtb020;
    requirement r_req_gtb_021 : RecordUnderItsOwnID_Gtb021;
    requirement r_req_gtb_022 : FixedFieldsOfANode_Gtb022;
    requirement r_req_gtb_023 : ContextGraphTables_Gtb023;
    requirement r_req_gtb_024 : ContextRecordShape_Gtb024;
    requirement r_req_gtb_025 : ContextEdgeEnds_Gtb025;
    requirement r_req_gtb_026 : ContextHeaderMembers_Gtb026;
    requirement r_req_gtb_027 : InputThatCannotBeChecked_Gtb027;
    requirement r_req_gtb_028 : SizeOfARecord_Gtb028;
    requirement r_req_gtb_029 : ScopedIDOfAStepOrConnection_Gtb029;
    requirement r_req_gtb_030 : HeaderNamesOnlyItsOwnMembers_Gtb030;
    requirement r_req_gtb_031 : TheFirstSlashSeparates_Gtb031;
    requirement r_req_gtb_032 : SameRefusalsInBothPlaces_Gtb032;
    requirement r_req_gtb_033 : OneRegistryOfKinds_Gtb033;
    requirement r_req_gtb_034 : TheEightWorkflowRulesInOrder_Gtb034;
    requirement r_req_gtb_035 : TheRulesOfAContextGraph_Gtb035;
    requirement r_req_gtb_036 : WhichKindsCanRun_Gtb036;
    requirement r_req_gtb_037 : TheRuleReport_Gtb037;
    requirement r_req_gtb_038 : NoKindMeansWorkflowForTheCheck_Gtb038;
    requirement r_req_gtb_039 : UnknownKindInACheck_Gtb039;
    requirement r_req_gtb_040 : ACheckNeverRaises_Gtb040;
    requirement r_req_gtb_041 : Rule1StepIdentity_Gtb041;
    requirement r_req_gtb_042 : Rule2KindOfStep_Gtb042;
    requirement r_req_gtb_043 : Rule3ConnectionEnds_Gtb043;
    requirement r_req_gtb_044 : Rule4DuplicateConnection_Gtb044;
    requirement r_req_gtb_045 : Rule5Adjacency_Gtb045;
    requirement r_req_gtb_046 : Rule6OneWriter_Gtb046;
    requirement r_req_gtb_047 : Rule7SessionSettingAndStopLimit_Gtb047;
    requirement r_req_gtb_048 : Rule8Cycle_Gtb048;
    requirement r_req_gtb_049 : RefusalOfARunTheKindFirstAndAlone_Gtb049;
    requirement r_req_gtb_050 : RefusalOfARunRulesThenInputs_Gtb050;
    requirement r_req_gtb_051 : UnsuppliedInput_Gtb051;
    requirement r_req_gtb_052 : TheDocumentFormKeepsItsFiveRules_Gtb052;
    requirement r_req_gtb_053 : OneLoadedGraphFromTheStoredForm_Gtb053;
    requirement r_req_gtb_054 : StepsKeepTheirFieldsAndTheirPosition_Gtb054;
    requirement r_req_gtb_055 : ConnectionsKeepTheirFieldsAndTheirPosition_Gtb055;
    requirement r_req_gtb_056 : TheGraphSOwnFields_Gtb056;
    requirement r_req_gtb_057 : MalformedItemsAreLeftOutNeverAnError_Gtb057;
    requirement r_req_gtb_058 : LoadingChangesNothing_Gtb058;
    requirement r_req_gtb_059 : TheGraphRulesReadTheLoadedGraph_Gtb059;
    requirement r_req_gtb_060 : TheSameRuleAnswersAsBefore_Gtb060;
    requirement r_req_gtb_061 : WhatTheHeaderOfAContextGraphMayHold_Gtb061;
    requirement r_req_gtb_062 : AMalformedHeaderIsRefused_Gtb062;
    requirement r_req_gtb_063 : TheSchemaFollowsFromTheFieldList_Gtb063;
    requirement r_req_gtb_064 : AtLeastOneOfAGroup_Gtb064;
    requirement r_req_gtb_065 : CategoriesAreOpen_Gtb065;
    requirement r_req_gtb_066 : TheCategoriesOfAHeaderAsSchemas_Gtb066;
    requirement r_req_gtb_067 : AProcessingStepNamesATool_Gtb067;
    requirement r_req_gtb_068 : TheHeaderRule_Gtb068;
    requirement r_req_gtb_069 : TheCategoryRule_Gtb069;
    requirement r_req_gtb_070 : TheBudgetRule_Gtb070;
    requirement r_req_gtb_071 : TheSourceNoteRule_Gtb071;
    requirement r_req_gtb_072 : TheRelationRule_Gtb072;
    requirement r_req_rtb_001 : SharedStateHeld_Rtb001;
    requirement r_req_rtb_002 : RunResults_Rtb002;
    requirement r_req_rtb_003 : VotesStored_Rtb003;
    requirement r_req_rtb_004 : MemoryRecords_Rtb004;
    requirement r_req_rtb_005 : TasksAndMemosExact_Rtb005;
    requirement r_req_rtb_006 : SourceTrustStored_Rtb006;
    requirement r_req_rtb_007 : SkillRunsStored_Rtb007;
    requirement r_req_rtb_008 : TransformMetaStored_Rtb008;
    requirement r_req_rtb_009 : TransformsStored_Rtb009;
    requirement r_req_rtb_010 : ArrangementsStored_Rtb010;
    requirement r_req_rtb_011 : RecordsOfChangesStored_Rtb011;
    requirement r_req_rtb_040 : TheRecordOfChangesAcceptsAMigrateRecord_Rtb040;
    requirement r_req_db_001 : PostgreSQLInAContainer_Db001;
    requirement r_req_db_002 : SharedStateHeld_Db002;
    requirement r_req_db_003 : ImmutableVersions_Db003;
    requirement r_req_db_004 : SchemaValidationOnWrite_Db004;
    requirement r_req_db_005 : Accounts_Db005;
    requirement r_req_db_006 : ChangeNotification_Db006;
    requirement r_req_db_007 : ReversibleMoveFromFiles_Db007;
    requirement r_req_db_008 : BackupAndRestore_Db008;
    requirement r_req_db_009 : LibraryExportAndSeed_Db009;
    requirement r_req_db_010 : RunResults_Db010;
    requirement r_req_db_011 : ContextGraphsStored_Db011;
    requirement r_req_db_012 : VotesStored_Db012;
    requirement r_req_db_013 : MemoryRecords_Db013;
    requirement r_req_db_014 : TasksAndMemosExact_Db014;
    requirement r_req_db_015 : SourceTrustStored_Db015;
    requirement r_req_db_016 : ReachableOnlyInsideTheHostNetwork_Db016;
    requirement r_req_db_017 : OwnContainer_Db017;
    requirement r_req_db_018 : ExampleWorkflowsAsSeedData_Db018;
    requirement r_req_evl_001 : HarnessWithRepeats_Evl001;
    requirement r_req_evl_002 : DecisionsOnHeldOutCases_Evl002;
    requirement r_req_evl_003 : JudgeCalibration_Evl003;
    requirement r_req_evl_004 : VersionsRecordedPerRun_Evl004;
    requirement r_req_evl_005 : BaselinePerShippedWorkflow_Evl005;
    requirement r_req_evl_006 : SkillPathDocumented_Evl006;
    requirement r_req_evl_007 : MeasureLatencyAndFrameRate_Evl007;
    requirement r_req_evl_008 : VariantsComparedOnEqualCases_Evl008;
    requirement r_req_evl_009 : BenchmarksOfTheExampleWorkflows_Evl009;
    requirement r_req_evl_010 : ExampleWorkflowsAsProofOfConcept_Evl010;
    requirement r_req_evl_011 : ReachThePlatformOnlyThroughIF105_Evl011;
    requirement r_req_evl_012 : TheDigestTargetSendsTheOptionsOfTheStep_Evl012;
    requirement r_req_evl_013 : TheDigestTargetSendsTheContextLengthOfThePin_Evl013;
    requirement r_req_evl_014 : ACaseMayHoldItsInputTextByReference_Evl014;
    requirement r_req_evl_015 : AReferenceThatDoesNotMatchStopsTheRun_Evl015;
    requirement r_req_opr_001 : OneFileOneCommand_Opr001;
    requirement r_req_opr_002 : FirstAccountAtInstallation_Opr002;
    requirement r_req_opr_003 : MissingOptionsReported_Opr003;
    requirement r_req_opr_004 : OrderlyShutdown_Opr004;
    requirement r_req_opr_005 : BackupAndRestoreOfAllData_Opr005;
    requirement r_req_opr_006 : Runbook_Opr006;
    requirement r_req_opr_007 : ComposeStack_Opr007;
    requirement r_req_opr_008 : PrivateAccessOnly_Opr008;
    requirement r_req_opr_009 : FreeAndOpen_Opr009;
    requirement r_req_opr_010 : HardwareConfiguration_Opr010;
    requirement r_req_opr_011 : DatabaseDriverInTheReleaseImage_Opr011;
    requirement r_req_opr_013 : TheLivingMVPWritesOnlyItsOwnData_Opr013;
    requirement r_req_ops_001 : HarnessWithRepeats_Ops001;
    requirement r_req_ops_002 : DecisionsOnHeldOutCases_Ops002;
    requirement r_req_ops_003 : JudgeCalibration_Ops003;
    requirement r_req_ops_004 : VersionsRecordedPerRun_Ops004;
    requirement r_req_ops_005 : BaselinePerShippedWorkflow_Ops005;
    requirement r_req_ops_006 : SkillPathDocumented_Ops006;
    requirement r_req_ops_007 : OneFileOneCommand_Ops007;
    requirement r_req_ops_008 : FirstAccountAtInstallation_Ops008;
    requirement r_req_ops_009 : MissingOptionsReported_Ops009;
    requirement r_req_ops_010 : OrderlyShutdown_Ops010;
    requirement r_req_ops_011 : BackupAndRestoreOfAllData_Ops011;
    requirement r_req_ops_012 : Runbook_Ops012;
    requirement r_req_ops_013 : ComposeStack_Ops013;
    requirement r_req_ops_014 : PrivateAccessOnly_Ops014;
    requirement r_req_ops_015 : FreeAndOpen_Ops015;
    requirement r_req_ops_016 : HardwareConfiguration_Ops016;
    requirement r_req_ops_017 : MeasureLatencyAndFrameRate_Ops017;
    requirement r_req_ops_018 : VariantsComparedOnEqualCases_Ops018;
    requirement r_req_ops_019 : BenchmarksOfTheExampleWorkflows_Ops019;
    requirement r_req_ops_020 : ExampleWorkflowsAsProofOfConcept_Ops020;
    requirement r_req_ga_001 : GraphsAsNodesAndEdges_Ga001;
    requirement r_req_ga_002 : EditAsJSON_Ga002;
    requirement r_req_ga_003 : GraphRulesBeforeSaving_Ga003;
    requirement r_req_ga_004 : VersionsHistoryAndDiff_Ga004;
    requirement r_req_ga_005 : WorkThroughTheBackendAPI_Ga005;
    requirement r_req_ga_006 : ContextGraphsEdited_Ga006;
    requirement r_req_ga_007 : LoginRequired_Ga007;
    requirement r_req_ga_008 : LibraryExportAndSeed_Ga008;
    requirement r_req_ga_009 : PlainStackWithAVendoredLibrary_Ga009;
    requirement r_req_ga_010 : NoOutsideRequest_Ga010;
    requirement r_req_ga_011 : OwnContainer_Ga011;
    requirement r_req_ga_012 : TheWholeFrame_Ga012;
    requirement r_req_ga_013 : AreasOfLaterSubgoals_Ga013;
    requirement r_req_ga_014 : TheMainAppSDesignTokens_Ga014;
    requirement r_req_ga_015 : StylesOnlyFromTheTokens_Ga015;
    requirement r_req_ga_016 : LightAndDark_Ga016;
    requirement r_req_ga_017 : GraphStatus_Ga017;
    requirement r_req_ga_018 : WhichStoreIsShown_Ga018;
    requirement r_req_ga_019 : TheListOfGraphs_Ga019;
    requirement r_req_ga_020 : FilterByNameOrDescription_Ga020;
    requirement r_req_ga_021 : OpeningAGraph_Ga021;
    requirement r_req_ga_022 : NotLoggedIn_Ga022;
    requirement r_req_ga_023 : TheStoreDoesNotAnswer_Ga023;
    requirement r_req_ga_045 : AnotherFailureIsSaid_Ga045;
    requirement r_req_ga_024 : EveryStepAndConnection_Ga024;
    requirement r_req_ga_025 : WhatCannotBeDrawn_Ga025;
    requirement r_req_ga_026 : KindsOfStepAtAGlance_Ga026;
    requirement r_req_ga_027 : AMarkOnlyWhereAttentionIsNeeded_Ga027;
    requirement r_req_ga_028 : AGraphOfAnotherKind_Ga028;
    requirement r_req_ga_029 : StoredTextStaysText_Ga029;
    requirement r_req_ga_030 : TheSavedArrangement_Ga030;
    requirement r_req_ga_031 : TheSamePictureEveryTime_Ga031;
    requirement r_req_ga_032 : AMovedStepStays_Ga032;
    requirement r_req_ga_033 : TheLayeredReset_Ga033;
    requirement r_req_ga_034 : SettingsInOnePlace_Ga034;
    requirement r_req_ga_035 : SettingsRemembered_Ga035;
    requirement r_req_ga_036 : ContentOfTheSelection_Ga036;
    requirement r_req_ga_044 : NothingSelected_Ga044;
    requirement r_req_ga_037 : TrustAndLifecycleInWords_Ga037;
    requirement r_req_ga_038 : TheHistoryList_Ga038;
    requirement r_req_ga_039 : AnEarlierVersion_Ga039;
    requirement r_req_ga_040 : PreviousAndNext_Ga040;
    requirement r_req_ga_041 : ByKeyboard_Ga041;
    requirement r_req_ga_042 : NothingFromOutside_Ga042;
    requirement r_req_ga_043 : WhatThePageWrites_Ga043;
    requirement r_req_ga_056 : EditOpensAWorkingCopy_Ga056;
    requirement r_req_ga_057 : AddAStep_Ga057;
    requirement r_req_ga_058 : RemoveAStepOrAConnection_Ga058;
    requirement r_req_ga_059 : DrawAConnectionInThePicture_Ga059;
    requirement r_req_ga_060 : ConnectThroughTheForm_Ga060;
    requirement r_req_ga_061 : TheRuleReportAfterEveryChange_Ga061;
    requirement r_req_ga_062 : NoKeepWhileARuleIsBroken_Ga062;
    requirement r_req_ga_090 : OneCheckWhenEditingStarts_Ga090;
    requirement r_req_ga_063 : UndoAndRedo_Ga063;
    requirement r_req_ga_064 : APlacedStepCanBeMovedAgain_Ga064;
    requirement r_req_ga_065 : Keep_Ga065;
    requirement r_req_ga_066 : AConflictLosesNothing_Ga066;
    requirement r_req_ga_067 : ARefusedKeepOrRestoreIsSaid_Ga067;
    requirement r_req_ga_068 : DiscardAsksFirst_Ga068;
    requirement r_req_ga_069 : LeavingAnEditingSessionAsksFirst_Ga069;
    requirement r_req_ga_070 : RestoreBesideEachOlderVersion_Ga070;
    requirement r_req_ga_071 : RestoreTheVersionShown_Ga071;
    requirement r_req_ga_072 : TheFormOfAStep_Ga072;
    requirement r_req_ga_073 : OtherFieldsAsText_Ga073;
    requirement r_req_ga_074 : AValueThatDoesNotFitIsRefused_Ga074;
    requirement r_req_ga_075 : AChoiceFromTheToolbox_Ga075;
    requirement r_req_ga_076 : TheFieldsOfAConnection_Ga076;
    requirement r_req_ga_077 : AKindThePageHasNeverSeen_Ga077;
    requirement r_req_ga_078 : AKindTheEditorCannotChange_Ga078;
    requirement r_req_ga_079 : TheSidePanel_Ga079;
    requirement r_req_ga_080 : TheLeftColumnWhileEditing_Ga080;
    requirement r_req_ga_081 : UndoAndRedoInTheActionsRow_Ga081;
    requirement r_req_ga_082 : RuleReportAndKeepStayInView_Ga082;
    requirement r_req_ga_083 : TabOrderFollowsTheReadingOrder_Ga083;
    requirement r_req_ga_084 : TheEditorInLightAndDark_Ga084;
    requirement r_req_ga_085 : EditingByKeyboard_Ga085;
    requirement r_req_ga_086 : NoEditingControlForAnotherAccount_Ga086;
    requirement r_req_ga_087 : ContentInTheEditorIsText_Ga087;
    requirement r_req_ga_088 : AC1InTheBrowser_Ga088;
    requirement r_req_ga_089 : AC2InTheBrowser_Ga089;
    requirement r_req_ga_046 : TheStepTypesAreTheGraphSCategories_Ga046;
    requirement r_req_ga_047 : ASourceNoteOnEveryItem_Ga047;
    requirement r_req_ga_048 : OnlyRelationsTheTwoEndsAllow_Ga048;
    requirement r_req_ga_049 : TheHeaderEditedAsJSONText_Ga049;
    requirement r_req_ga_050 : HeaderTextThatIsNotJSON_Ga050;
    requirement r_req_ga_051 : CopyCategoriesAndRelationsFromAnotherGraph_Ga051;
    requirement r_req_ga_052 : ShapeColourAndWordsPerCategory_Ga052;
    requirement r_req_ga_053 : TheLegendOfAContextGraph_Ga053;
    requirement r_req_ga_054 : ContextContentIsShownAsText_Ga054;
    requirement r_req_ga_055 : AC1InTheBrowser_Ga055;
    requirement r_req_ga_140 : TheSaveArrangementButton_Ga140;
    requirement r_req_ga_141 : AllDrawnPlacesInOneRequest_Ga141;
    requirement r_req_ga_142 : TheSaveIsSaid_Ga142;
    requirement r_req_ga_143 : KeepSavesThePlacesOnce_Ga143;
    requirement r_req_ga_144 : NoSaveOnAnEarlierVersion_Ga144;
    requirement r_req_ga_145 : NoSaveDuringAPlaybackOrComparison_Ga145;
    requirement r_req_ga_146 : WhenTheCopyFormIsOffered_Ga146;
    requirement r_req_ga_147 : OnlyGraphsACopyCanGoTo_Ga147;
    requirement r_req_ga_148 : TheStepSIDAsTheProposedName_Ga148;
    requirement r_req_ga_149 : OneCopyRequest_Ga149;
    requirement r_req_ga_150 : ACopyMadeIsSaid_Ga150;
    requirement r_req_ga_151 : ARefusedCopyIsNamedInWords_Ga151;
    requirement r_req_ga_152 : CopyFormNoticesAndBandAsText_Ga152;
    requirement r_req_ga_153 : NoChangeOfferedWhileTheLiveStoreDoesNotAnswer_Ga153;
    requirement r_req_ga_154 : TheReasonInTheStatusBand_Ga154;
    requirement r_req_ga_155 : AWriteRefusedForTheStoreKeepsTheWorkingCopy_Ga155;
    requirement r_req_ga_156 : TryAgainAsksTheStoreOnce_Ga156;
    requirement r_req_ga_159 : TheStoreStillDoesNotAnswer_Ga159;
    requirement r_req_ga_157 : ACopyThatLagsIsSaid_Ga157;
    requirement r_req_ga_158 : UntrustedAndMissingStepsDifferByTheirBorder_Ga158;
    requirement r_req_kok_001 : ServicesFromOneSetUpCall_Kok001;
    requirement r_req_kok_002 : AWrongStoreSettingOpensNothing_Kok002;
    requirement r_req_kok_003 : TwoBuildsShareNothing_Kok003;
    requirement r_req_kok_004 : ATableNamedLikeACoreTableIsRefused_Kok004;
    requirement r_req_kok_005 : TheSetUpChangesNoOtherModuleSState_Kok005;
    requirement r_req_kok_006 : OneValueForWhatAnAgentBrings_Kok006;
    requirement r_req_kok_007 : ATableOfAnotherSetIsRefused_Kok007;
    requirement r_req_kok_008 : TwoAgentsKeepTheirOwnRecordsApart_Kok008;
    requirement r_req_kok_009 : TheCoreSRecordsAreShared_Kok009;
    requirement r_req_kok_010 : AChangeNoticeGoesToTheOwnerOfTheTable_Kok010;
    requirement r_req_kok_011 : MIAKeepsHerRecordNames_Kok011;
    requirement r_req_kok_012 : TheSameAgentTwiceIsIgnored_Kok012;
    requirement r_req_kok_013 : TwoInstancesOnOneDatabaseHearEachOther_Kok013;
    requirement r_req_kok_014 : AChangeNoticeOfACoreRecordGoesToEveryAgent_Kok014;
    requirement r_req_kok_015 : TheSecondWriterOfOneVersionIsRefused_Kok015;
    requirement r_req_kok_016 : ABuildProposesAndConfirmsNothingByItself_Kok016;
    requirement r_req_kok_017 : ARefusedBuildStartsNoRun_Kok017;
    requirement r_req_kok_018 : TheContextReadKeepsItsBudgetAndOrder_Kok018;
    requirement r_req_kok_019 : AReadOrBuildThatCannotRunFailsPlainly_Kok019;
    requirement r_req_kok_020 : ChatAndUsage_Kok020;
    requirement r_req_kok_021 : AnUnreachableModelServerIsNamed_Kok021;
    requirement r_req_kok_022 : AChatCallIsServedBeforeBackgroundCalls_Kok022;
    requirement r_req_kok_023 : ModelProfilesAreOneValue_Kok023;
    requirement r_req_kok_024 : AFailedCallFreesTheModelTurn_Kok024;
    requirement r_req_kok_025 : ASwitchToAnUnknownProfileChangesNothing_Kok025;
    requirement r_req_kok_026 : AnOwnerWritesAndAnotherAccountReads_Kok026;
    requirement r_req_kok_027 : NoAccountIsNotLoggedIn_Kok027;
    requirement r_req_kok_028 : AChangeOfOwnerTakesEffectAtOnce_Kok028;
    requirement r_req_kok_029 : TheCoreKeepsNoAccounts_Kok029;
    requirement r_req_kok_030 : AFailingAccessCheckChangesNothing_Kok030;
    requirement r_req_kok_031 : OneImplementationOfTheEditSemantics_Kok031;
    requirement r_req_kok_032 : ARefusalIsTheSameWhoeverAsks_Kok032;
    requirement r_req_kok_033 : TheLibraryRestoresAGraphWithoutTheWebModule_Kok033;
    requirement r_req_kok_034 : TheCoreIsOnePackageUsedInTheSameProcess_Kok034;
    requirement r_req_kok_035 : NoImportOfAnAgentOrWebModule_Kok035;
    requirement r_req_kok_036 : NoWebFrameworkOutsideTheGraphWebPart_Kok036;
    requirement r_req_kok_037 : ADefaultThatNamesMIAIsReplaceable_Kok037;
    requirement r_req_kok_038 : AnotherAgentSeesNoneOfMIASDefaults_Kok038;
    requirement r_req_kok_039 : TheCoreSOwnTestsRunWithoutMIA_Kok039;
    requirement r_req_kok_040 : RecordsWrittenBeforeTheSeparationAreReadUnchanged_Kok040;
    requirement r_req_kok_041 : ARecordedRunReplaysToItsRecordedResult_Kok041;
    requirement r_req_kok_042 : TheTrustRulesApplyToEveryAgent_Kok042;
    requirement r_req_kok_043 : TheDescriptionNamesTheTrustedCodeProperty_Kok043;
    requirement r_req_kok_044 : ARunThatWasNotReplayableIsNamed_Kok044;
    requirement r_req_kok_045 : TrustedCodeCanBeSwitchedOff_Kok045;
    requirement r_req_kok_046 : TheQualityChecksRunCleanOnThePackage_Kok046;
    requirement r_req_kok_047 : TheQualityConfigurationIsProtected_Kok047;
    requirement r_req_kok_048 : ADescriptionThatIsEnoughToBuildAnAgent_Kok048;
    requirement r_req_kok_049 : TheExamplesOfTheDescriptionRunAsWritten_Kok049;
    requirement r_req_kok_050 : MIANamesOneVersionOfTheCore_Kok050;
    requirement r_req_kok_051 : MIAMovesToAnotherVersionOnlyOnPurpose_Kok051;
    requirement r_req_kok_052 : TheCoreBringsTheFilesItsPartsUse_Kok052;
    requirement r_req_kok_053 : AnAgentSOwnEntriesBesideTheCoreS_Kok053;
    requirement r_req_cgb_001 : TheBuilderIsTheStoredWorkflowContextBuild_Cgb001;
    requirement r_req_cgb_002 : ItsStepsFromTheDocumentToTheCheckedProposals_Cgb002;
    requirement r_req_cgb_003 : ABuilderRunIsRecordedLikeAnyRun_Cgb003;
    requirement r_req_cgb_004 : TheWorkflowWritesIntoNoContextGraph_Cgb004;
    requirement r_req_cgb_050 : AModelServerThatFailsEndsTheRun_Cgb050;
    requirement r_req_cgb_005 : TextAndMarkdownAreReadAsTheyAre_Cgb005;
    requirement r_req_cgb_006 : TheTextOfAPDF_Cgb006;
    requirement r_req_cgb_007 : OtherFormatsAreRefused_Cgb007;
    requirement r_req_cgb_008 : ADocumentWithoutTextIsRefused_Cgb008;
    requirement r_req_cgb_009 : ChunksAtSentenceBorders_Cgb009;
    requirement r_req_cgb_010 : TheStepForItemsAndRelations_Cgb010;
    requirement r_req_cgb_011 : TheStepForDefinitionsAndFacts_Cgb011;
    requirement r_req_cgb_012 : TheModelOptionsOfOption1_Cgb012;
    requirement r_req_cgb_013 : TheModelOfARun_Cgb013;
    requirement r_req_cgb_044 : OneWarmUpRequestBeforeTheFirstChunk_Cgb044;
    requirement r_req_cgb_014 : AnItemSNameMustOccurInTheDocument_Cgb014;
    requirement r_req_cgb_015 : ADefinitionOrFactMustQuoteWordForWord_Cgb015;
    requirement r_req_cgb_016 : AnItemSQuoteMustNameIt_Cgb016;
    requirement r_req_cgb_017 : BothEndsOfARelationInItsQuote_Cgb017;
    requirement r_req_cgb_018 : RefusedProposalsAreListedWithTheirReason_Cgb018;
    requirement r_req_cgb_048 : EachPassageOfAnAcceptedProposalSaysWhetherItIsVerbatim_Cgb048;
    requirement r_req_cgb_049 : TheRunRecordsHowManyPassagesDeviate_Cgb049;
    requirement r_req_cgb_019 : SameNamesAreOneProposal_Cgb019;
    requirement r_req_cgb_020 : MatchesWithTheChosenGraphAreMarked_Cgb020;
    requirement r_req_cgb_021 : TheComparisonRunsBeforeTheMerge_Cgb021;
    requirement r_req_cgb_022 : TheLimitsComeFromSettings_Cgb022;
    requirement r_req_cgb_023 : NoNewChunkAfterTheSecondsLimit_Cgb023;
    requirement r_req_cgb_024 : AtMostTheProposalLimit_Cgb024;
    requirement r_req_cgb_025 : TheLimitReachedIsNamed_Cgb025;
    requirement r_req_cgb_026 : TheRunBudgetLetsTheGateAct_Cgb026;
    requirement r_req_cgb_027 : InstructionLikeTextIsFlagged_Cgb027;
    requirement r_req_cgb_028 : OnTheSameRepliesTheWorkflowGivesOption1SProposals_Cgb028;
    requirement r_req_cgb_029 : TheQualityOfTheShippedPathIsDecidedOnItsOwnSample_Cgb029;
    requirement r_req_cgb_030 : TheMeasuredPairs_Cgb030;
    requirement r_req_cgb_031 : ARunOutsideTheMeasuredPairsIsMarked_Cgb031;
    requirement r_req_cgb_032 : DefinitionsAndFactsAreOfferedOnlyWhenMeasured_Cgb032;
    requirement r_req_cgb_033 : TheReadStageReadsTheGraphOfItsDescriptor_Cgb033;
    requirement r_req_cgb_034 : WithoutAVersionTheLatest_Cgb034;
    requirement r_req_cgb_035 : BestWordOverlapFirst_Cgb035;
    requirement r_req_cgb_036 : NoMoreThanTheBudget_Cgb036;
    requirement r_req_cgb_037 : TheReadStageRecordsWhatItRead_Cgb037;
    requirement r_req_cgb_038 : OnlyConfirmedItemsReachAStep_Cgb038;
    requirement r_req_cgb_039 : FilesAndFolders_Cgb039;
    requirement r_req_cgb_040 : OneBuildPerFileThroughTheRoute_Cgb040;
    requirement r_req_cgb_041 : WhatTheCommandPrints_Cgb041;
    requirement r_req_cgb_042 : AFailedFileDoesNotStopTheOthers_Cgb042;
    requirement r_req_cgb_043 : TheOwnerSSession_Cgb043;
    requirement r_req_ga_200 : ProposedItemsLookDifferent_Ga200;
    requirement r_req_ga_201 : ConfirmSelected_Ga201;
    requirement r_req_ga_202 : BuildFromFile_Ga202;
    requirement r_req_ga_203 : TheWarningBeforeTheProposals_Ga203;
    requirement r_req_ga_204 : TheSummaryOfABuild_Ga204;
    requirement r_req_ga_205 : TheSourceOfAnItemAndItsOriginal_Ga205;
    requirement r_req_ga_206 : WhoConfirmedAndWhen_Ga206;
    requirement r_req_ga_207 : ConfirmAllProposed_Ga207;
    requirement r_req_ga_208 : TheRefusedProposalsOfABuild_Ga208;
    requirement r_req_ga_209 : TheConnectionsOfABuildAreConfirmedWithTheirItems_Ga209;
    requirement r_req_ga_210 : AChangedPassageIsShownAsChanged_Ga210;
    requirement r_req_ga_211 : TheSourceOfAConnectionAndItsChangedPassages_Ga211;
    requirement r_req_api_090 : StartABuild_Api090;
    requirement r_req_api_091 : TheStateAndResultOfABuild_Api091;
    requirement r_req_api_092 : ProposalsSavedAsMarkedItems_Api092;
    requirement r_req_api_093 : CategoriesAndRelationTypesForTheProposals_Api093;
    requirement r_req_api_094 : WithdrawnManualEntryHappensInTheEditor_Api094;
    requirement r_req_api_095 : OnlyTheOwner_Api095;
    requirement r_req_ctq_001 : RecordACorpusOnce_Ctq001;
    requirement r_req_ctq_002 : CorporaStayPrivate_Ctq002;
    requirement r_req_ctq_003 : GoldReviewLeftOutOfTheCorpus_Ctq003;
    requirement r_req_ctq_004 : RefuseAGraphBuiltFromTheGoldReview_Ctq004;
    requirement r_req_ctq_005 : RefuseACorpusHoldingTheGoldReview_Ctq005;
    requirement r_req_ctq_006 : GoldFindingsFromTheOwnerSList_Ctq006;
    requirement r_req_ctq_007 : OneReviewRunPerQuestionAndCondition_Ctq007;
    requirement r_req_ctq_008 : TheWithoutCondition_Ctq008;
    requirement r_req_ctq_009 : AllReviewRunsBeforeTheFirstJudgeCall_Ctq009;
    requirement r_req_ctq_010 : AReviewRunOverItsBudget_Ctq010;
    requirement r_req_ctq_011 : CoverageVerdictWithAQuote_Ctq011;
    requirement r_req_ctq_012 : AQuoteNotInTheReview_Ctq012;
    requirement r_req_ctq_013 : PairVerdictInBothOrders_Ctq013;
    requirement r_req_ctq_014 : JudgePinAndOptions_Ctq014;
    requirement r_req_ctq_015 : JudgesHaveNoAccess_Ctq015;
    requirement r_req_ctq_016 : ReviewOutputsReachAJudgeAsData_Ctq016;
    requirement r_req_ctq_017 : CoverageVerdictsAgreeWithTheOwner_Ctq017;
    requirement r_req_ctq_033 : CoverageVerdictsAreNotLenient_Ctq033;
    requirement r_req_ctq_018 : VerdictsIgnoreInstructionsInReviewOutputs_Ctq018;
    requirement r_req_ctq_019 : Better_Ctq019;
    requirement r_req_ctq_020 : Worse_Ctq020;
    requirement r_req_ctq_021 : NoDifference_Ctq021;
    requirement r_req_ctq_022 : NotDecided_Ctq022;
    requirement r_req_ctq_023 : AnUnrelatedGraphIsNeverBetter_Ctq023;
    requirement r_req_ctq_024 : DrawTheOwnerSSample_Ctq024;
    requirement r_req_ctq_025 : StricterAndMoreLenientCountedApart_Ctq025;
    requirement r_req_ctq_026 : OwnerCorrectionsKeptWithTheirDate_Ctq026;
    requirement r_req_ctq_027 : JudgeNotTrusted_Ctq027;
    requirement r_req_ctq_028 : TheReport_Ctq028;
    requirement r_req_ctq_029 : TheRecordNamesEveryInputAndVersion_Ctq029;
    requirement r_req_ctq_030 : ARepeatedComparison_Ctq030;
    requirement r_req_ctq_031 : AComparisonRunsAsABackgroundJob_Ctq031;
    requirement r_req_ctq_032 : TellTheOwnerWhenItEnds_Ctq032;
    requirement r_req_ctq_054 : CoreTermGiven_Ctq054;
    requirement r_req_ctq_034 : KeywordWithTheCoreConcept_Ctq034;
    requirement r_req_ctq_035 : TwoOpenAlexSearchesPerQuery_Ctq035;
    requirement r_req_ctq_036 : EmptyConceptsLeftOut_Ctq036;
    requirement r_req_ctq_037 : Seeds_Ctq037;
    requirement r_req_ctq_038 : SnowballBothWays_Ctq038;
    requirement r_req_ctq_039 : LinksCounted_Ctq039;
    requirement r_req_ctq_040 : OrderOfTheCandidates_Ctq040;
    requirement r_req_ctq_041 : ScreeningLimitAppliedToTheOrder_Ctq041;
    requirement r_req_ctq_042 : OneStepVersionForBothWorkflows_Ctq042;
    requirement r_req_ctq_043 : Reader_Ctq043;
    requirement r_req_ctq_044 : ReaderFallback_Ctq044;
    requirement r_req_ctq_055 : TheReaderTimeLimitIsAnOption_Ctq055;
    requirement r_req_ctq_056 : ABadReaderTimeLimitStopsTheStart_Ctq056;
    requirement r_req_ctq_045 : SplitSmallCapsRejoined_Ctq045;
    requirement r_req_ctq_046 : HeadingsRecognised_Ctq046;
    requirement r_req_ctq_047 : BodyEnd_Ctq047;
    requirement r_req_ctq_048 : ConclusionChosen_Ctq048;
    requirement r_req_ctq_049 : TextsWithoutHeadings_Ctq049;
    requirement r_req_ctq_050 : OpenAlexKeySentAsAHeader_Ctq050;
    requirement r_req_ctq_051 : KeyKeptOutOfURLsCacheAndLog_Ctq051;
    requirement r_req_ctq_052 : WhereTheKeyIsStored_Ctq052;
    requirement r_req_ctq_053 : OpenAlexBudgetUsedUp_Ctq053;
    requirement r_req_api_105 : CreateAnEmptyGraph_Api105;
    requirement r_req_api_106 : AnIDInUseIsRefused_Api106;
    requirement r_req_api_107 : AnIDOrKindTheStoreCannotKeepIsRefused_Api107;
    requirement r_req_api_108 : CreateIsAnOwnerAction_Api108;
    requirement r_req_api_109 : TheEmptyGraphPassesTheRulesOfItsKind_Api109;
    requirement r_req_api_110 : CreationIsInTheRecordOfChanges_Api110;
    requirement r_req_ga_212 : NewGraphButton_Ga212;
    requirement r_req_ga_213 : NewGraphForm_Ga213;
    requirement r_req_ga_214 : AfterCreatingTheGraphIsOpened_Ga214;
    requirement r_req_ga_223 : ARefusalIsSaidInTheForm_Ga223;
    requirement r_req_api_111 : TheGraphLimitsAreOptions_Api111;
    requirement r_req_api_112 : TheLabelLimitReachesThePage_Api112;
    requirement r_req_ga_215 : AnItemShowsItsName_Ga215;
    requirement r_req_ga_216 : StateApartFromCategory_Ga216;
    requirement r_req_ga_217 : AConnectionShowsItsRelation_Ga217;
    requirement r_req_ga_218 : TheIDStaysInThePanel_Ga218;
    requirement r_req_ga_219 : PlainDragMovesInEditMode_Ga219;
    requirement r_req_ga_220 : ShiftDragConnects_Ga220;
    requirement r_req_ga_221 : TheWayToConnectIsSaid_Ga221;
    requirement r_req_ga_222 : ALaterLineOnlyWhereAnAreaIsEmpty_Ga222;
    requirement r_req_deps_001 : NewVersionsOfThePythonPackages_Deps001;
    requirement r_req_deps_002 : DOMPurifyOfTheChatPage_Deps002;
    requirement r_req_deps_003 : SocketIoClientOfTheChatPage_Deps003;
    requirement r_req_deps_004 : RecordOfEachVendoredFile_Deps004;
    requirement r_req_deps_005 : LibrariesBuiltIntoAVendoredFile_Deps005;
    requirement r_req_deps_006 : ContentOfTheLock_Deps006;
    requirement r_req_deps_007 : VersionsInTheLock_Deps007;
    requirement r_req_deps_008 : LockAgreesWithThePinFiles_Deps008;
    requirement r_req_deps_009 : ReleaseImageInstallsFromTheLock_Deps009;
    requirement r_req_deps_010 : TestEnvironmentInstallsFromTheLock_Deps010;
    requirement r_req_deps_011 : PackagesOfTheTestVenv_Deps011;
    requirement r_req_deps_012 : PackagesOfTheReleaseImage_Deps012;
    requirement r_req_deps_013 : OnePipInTheImage_Deps013;
    requirement r_req_deps_014 : PartsTheFlawCheckNames_Deps014;
    requirement r_req_deps_015 : PartsNamedAsNotChecked_Deps015;
    requirement r_req_deps_016 : WhatTheFlawCheckSends_Deps016;
    requirement r_req_deps_017 : ReportOfAFlaw_Deps017;
    requirement r_req_deps_018 : OneFlawOneEntry_Deps018;
    requirement r_req_deps_019 : ServiceNotAnswering_Deps019;
    requirement r_req_deps_020 : UnreadablePartList_Deps020;
    requirement r_req_deps_021 : ExitStatus_Deps021;
    requirement r_req_deps_022 : OnlyOnRequest_Deps022;
    requirement r_req_deps_023 : FlawCheckNeedsNothingToInstall_Deps023;
    requirement r_req_deps_024 : NoListedFlawWithoutYourDecision_Deps024;
    requirement r_req_deps_025 : PassingChecksStayPassing_Deps025;
    requirement r_req_deps_026 : DifferencesAreAcceptedBeforeTheMerge_Deps026;
    requirement r_req_code_001 : StepTrustIsARecordOfItsOwn_Code001;
    requirement r_req_code_002 : OnlyTheOwnerTrustsAStep_Code002;
    requirement r_req_code_003 : TheFingerprintOfACodeStep_Code003;
    requirement r_req_code_004 : TheOwnerTakesTrustBack_Code004;
    requirement r_req_code_005 : AGraphCarriesNoTrust_Code005;
    requirement r_req_code_006 : BothTrustsAreCheckedBeforeAnyStep_Code006;
    requirement r_req_code_007 : ARefusalNamesTheStep_Code007;
    requirement r_req_code_008 : AMalformedCodeStepIsRefused_Code008;
    requirement r_req_code_009 : NoContainedSpaceNoCodeRun_Code009;
    requirement r_req_code_010 : TheCodeToolEntry_Code010;
    requirement r_req_code_011 : TheCodeRunsInTheSandboxWithTheInputsAsData_Code011;
    requirement r_req_code_012 : HostileCodeIsContained_Code012;
    requirement r_req_code_013 : TheOutputOfCodeIsData_Code013;
    requirement r_req_code_014 : TheMarkIsTheRealOne_Code014;
    requirement r_req_code_015 : AChangedTrustedStepStillRuns_Code015;
    requirement r_req_code_016 : TheRunRecordNamesWhatRan_Code016;
    requirement r_req_code_017 : TheTrustRoute_Code017;
    requirement r_req_code_018 : ThePageAction_Code018;
    requirement r_req_code_019 : StepTrustAndMovesOfGraphs_Code019;
    requirement r_req_code_024 : TrustShowsWithAReadCopy_Code024;
    requirement r_req_code_020 : TheReasonTextOfAStepAsStored_Code020;
    requirement r_req_code_021 : TheRouteForTheCodeTool_Code021;
    requirement r_req_code_022 : TheCodeToolIsThereAfterTheStart_Code022;
    requirement r_req_code_023 : ThePageActionForTheCodeTool_Code023;
    requirement r_req_ga_091 : TheEntriesOfTheShownVersion_Ga091;
    requirement r_req_ga_092 : WhoWhenAndFromWhichVersion_Ga092;
    requirement r_req_ga_093 : WhatAnEntryDid_Ga093;
    requirement r_req_ga_094 : TheReasonOrThatThereIsNone_Ga094;
    requirement r_req_ga_095 : TheKindOfRecordInWords_Ga095;
    requirement r_req_ga_096 : TheRecordIsText_Ga096;
    requirement r_req_ga_097 : APlaybackStartsAtTheStartVersion_Ga097;
    requirement r_req_ga_098 : ForwardAndBackOneStep_Ga098;
    requirement r_req_ga_099 : NoStepBeyondTheEnds_Ga099;
    requirement r_req_ga_100 : TheChangedPartIsMarked_Ga100;
    requirement r_req_ga_101 : AHeaderChangeIsNamed_Ga101;
    requirement r_req_ga_102 : TheEndOfAPlaybackAndLeavingIt_Ga102;
    requirement r_req_ga_103 : ChoosingASpan_Ga103;
    requirement r_req_ga_104 : TheRecordsOfASpanChained_Ga104;
    requirement r_req_ga_105 : EachVersionBoundaryMarked_Ga105;
    requirement r_req_ga_106 : ARestoreOrAVersionBeforeTheRecordIsANamedJump_Ga106;
    requirement r_req_ga_107 : AJumpIsOneStep_Ga107;
    requirement r_req_ga_108 : AnEntryIsAppliedOnlyWhereItFits_Ga108;
    requirement r_req_ga_109 : AnEntryThatDoesNotFitIsNamed_Ga109;
    requirement r_req_ga_110 : EachBoundaryAndTheEndChecked_Ga110;
    requirement r_req_ga_111 : ABoundaryThatDiffersIsNamedAndTheSpanGoesOn_Ga111;
    requirement r_req_ga_112 : ARouteThatFails_Ga112;
    requirement r_req_ga_113 : TheNetDifferenceListed_Ga113;
    requirement r_req_ga_114 : OldAndNewContent_Ga114;
    requirement r_req_ga_115 : BothVersionsInOnePicture_Ga115;
    requirement r_req_ga_116 : ThreeMarksEachWithItsWord_Ga116;
    requirement r_req_ga_117 : NoDifferenceIsSaid_Ga117;
    requirement r_req_ga_118 : TheListAndTheControlsInTheReplayPart_Ga118;
    requirement r_req_ga_119 : TheCurrentEntryHighlighted_Ga119;
    requirement r_req_ga_120 : TheLeftColumnKeepsTheSelection_Ga120;
    requirement r_req_ga_121 : PlacesKeptThroughAPlaybackAndAComparison_Ga121;
    requirement r_req_ga_122 : AnAddedStepIsPlacedWithoutMovingTheOthers_Ga122;
    requirement r_req_ga_124 : ReplayByKeyboard_Ga124;
    requirement r_req_ga_125 : NoControlAltersAnEntry_Ga125;
    requirement r_req_ga_126 : TheReplayPartOnlyReads_Ga126;
    requirement r_req_ga_127 : NoPlaybackWhileEditing_Ga127;
    requirement r_req_ga_128 : PlaybackAsTheBackendPlaysIt_Ga128;
    requirement r_req_ga_129 : DifferenceAsTheBackendDerivesIt_Ga129;
    requirement r_req_ga_130 : EveryVersionExplainedSeededSequences_Ga130;
    requirement r_req_ga_131 : TheSamePlaybackAfterAMove_Ga131;
    requirement r_req_ga_132 : AC1InTheBrowser_Ga132;
    requirement r_req_ga_133 : AC2InTheBrowser_Ga133;
    requirement r_req_ga_134 : AC3InTheBrowser_Ga134;
    requirement r_req_rcx_001 : FiveNamedGraphs_Rcx001;
    requirement r_req_rcx_002 : HeaderAndBudgetOfEachGraph_Rcx002;
    requirement r_req_rcx_003 : ASourceNoteOnEveryReadableItem_Rcx003;
    requirement r_req_rcx_004 : AChangeOfTheReviewSGraphIsAVersion_Rcx004;
    requirement r_req_rcx_005 : ARuleBreakingChangeIsRefused_Rcx005;
    requirement r_req_rcx_006 : TheRegistryListsTheFields_Rcx006;
    requirement r_req_rcx_007 : TheFirstItemIsOther_Rcx007;
    requirement r_req_rcx_008 : AMatchingFieldReadsTwoGraphs_Rcx008;
    requirement r_req_rcx_009 : AQuestionThatMatchesNoField_Rcx009;
    requirement r_req_rcx_010 : AnUnreadableRegistryLeavesNoFieldText_Rcx010;
    requirement r_req_rcx_011 : AFailedReadLeavesTheStepWithoutGraphText_Rcx011;
    requirement r_req_rcx_012 : TheReadIsTheExistingReadStage_Rcx012;
    requirement r_req_rcx_013 : TheDescriptorNamesNoVersion_Rcx013;
    requirement r_req_rcx_014 : ConfirmedItemsOnlyReachThePrompt_Rcx014;
    requirement r_req_rcx_015 : TheGraphTextIsMarkedAsData_Rcx015;
    requirement r_req_rcx_016 : TheSkillSToolsAndPermissionsStay_Rcx016;
    requirement r_req_rcx_017 : TheGraphTextStaysWithinTheBudget_Rcx017;
    requirement r_req_rcx_018 : ReviewAbstractReadsByField_Rcx018;
    requirement r_req_rcx_019 : ReviewFullReadsByField_Rcx019;
    requirement r_req_rcx_020 : ReviewSectionReadsByField_Rcx020;
    requirement r_req_rcx_021 : ReviewKeywordsReadsByField_Rcx021;
    requirement r_req_rcx_022 : ResearchPlanningReadsByField_Rcx022;
    requirement r_req_rcx_023 : NewVersionsBesideTheOld_Rcx023;
    requirement r_req_rcx_024 : TheRecordNamesGraphAndVersion_Rcx024;
    requirement r_req_rcx_025 : WhatTheRecordShowsPerRoute_Rcx025;
    requirement r_req_rcx_026 : TheStepLimitFollowsTheStepsAdded_Rcx026;
    requirement r_req_rcx_027 : TheTimeLimitStays_Rcx027;
    requirement r_req_rcx_028 : TheOwnerCanRunWithAndWithout_Rcx028;
    requirement r_req_rcx_029 : NoProgramFileChanges_Rcx029;
    requirement r_req_rcx_030 : TheHeadersPassTheRules_Rcx030;
    requirement r_req_rcx_031 : TheBudgetStartsAt800Tokens_Rcx031;
    requirement r_req_rcx_032 : EachStepReadsWhatItsRowNames_Rcx032;
    requirement r_req_rcx_033 : ANewFieldJoinsAsData_Rcx033;
    requirement r_req_rcx_034 : ARegistryWithoutAConfirmedItemLeavesNoFieldText_Rcx034;

    satisfy r_req_clv_001 by mia.frontEnd;
    satisfy r_req_clv_002 by mia.frontEnd;
    satisfy r_req_clv_003 by mia.frontEnd;
    satisfy r_req_clv_004 by mia.frontEnd;
    satisfy r_req_clv_005 by mia.frontEnd;
    satisfy r_req_clv_006 by mia.frontEnd;
    satisfy r_req_clv_007 by mia.frontEnd;
    satisfy r_req_clv_008 by mia.frontEnd;
    satisfy r_req_clv_009 by mia.frontEnd;
    satisfy r_req_clv_010 by mia.frontEnd;
    satisfy r_req_clv_011 by mia.frontEnd;
    satisfy r_req_clv_012 by mia.frontEnd;
    satisfy r_req_clv_013 by mia.frontEnd;
    satisfy r_req_clv_014 by mia.frontEnd;
    satisfy r_req_clv_015 by mia.frontEnd;
    satisfy r_req_clv_016 by mia.frontEnd;
    satisfy r_req_clv_017 by mia.frontEnd;
    satisfy r_req_clv_018 by mia.frontEnd;
    satisfy r_req_clv_019 by mia.frontEnd;
    satisfy r_req_clv_020 by mia.frontEnd;
    satisfy r_req_clv_021 by mia.frontEnd;
    satisfy r_req_clv_022 by mia.frontEnd;
    satisfy r_req_clv_023 by mia.frontEnd;
    satisfy r_req_clv_024 by mia.frontEnd;
    satisfy r_req_clv_030 by mia.frontEnd;
    satisfy r_req_clv_031 by mia.frontEnd;
    satisfy r_req_clv_032 by mia.frontEnd;
    satisfy r_req_clv_033 by mia.frontEnd;
    satisfy r_req_clv_034 by mia.frontEnd;
    satisfy r_req_clv_035 by mia.frontEnd;
    satisfy r_req_clv_036 by mia.frontEnd;
    satisfy r_req_clv_037 by mia.frontEnd;
    satisfy r_req_clv_038 by mia.frontEnd;
    satisfy r_req_clv_039 by mia.frontEnd;
    satisfy r_req_clv_040 by mia.frontEnd;
    satisfy r_req_clv_041 by mia.frontEnd;
    satisfy r_req_clv_042 by mia.frontEnd;
    satisfy r_req_clv_043 by mia.frontEnd;
    satisfy r_req_clv_044 by mia.frontEnd;
    satisfy r_req_clv_045 by mia.frontEnd;
    satisfy r_req_clv_046 by mia.frontEnd;
    satisfy r_req_clv_047 by mia.frontEnd;
    satisfy r_req_clv_048 by mia.frontEnd;
    satisfy r_req_clv_049 by mia.frontEnd;
    satisfy r_req_clv_050 by mia.frontEnd;
    satisfy r_req_clv_051 by mia.frontEnd;
    satisfy r_req_clv_052 by mia.frontEnd;
    satisfy r_req_clv_053 by mia.frontEnd;
    satisfy r_req_clv_054 by mia.frontEnd;
    satisfy r_req_clv_055 by mia.frontEnd;
    satisfy r_req_chv_001 by mia.frontEnd;
    satisfy r_req_chv_002 by mia.frontEnd;
    satisfy r_req_chv_003 by mia.frontEnd;
    satisfy r_req_chv_004 by mia.frontEnd;
    satisfy r_req_chv_005 by mia.frontEnd;
    satisfy r_req_chv_006 by mia.frontEnd;
    satisfy r_req_chv_007 by mia.frontEnd;
    satisfy r_req_chv_008 by mia.frontEnd;
    satisfy r_req_chv_009 by mia.frontEnd;
    satisfy r_req_chv_010 by mia.frontEnd;
    satisfy r_req_chv_011 by mia.frontEnd;
    satisfy r_req_chv_012 by mia.frontEnd;
    satisfy r_req_chv_013 by mia.frontEnd;
    satisfy r_req_chv_014 by mia.frontEnd;
    satisfy r_req_vpb_001 by mia.frontEnd;
    satisfy r_req_vpb_002 by mia.frontEnd;
    satisfy r_req_vpb_003 by mia.frontEnd;
    satisfy r_req_vpb_004 by mia.frontEnd;
    satisfy r_req_vpb_005 by mia.frontEnd;
    satisfy r_req_vpb_006 by mia.frontEnd;
    satisfy r_req_fe_001 by mia.frontEnd;
    satisfy r_req_fe_002 by mia.frontEnd;
    satisfy r_req_fe_003 by mia.frontEnd;
    satisfy r_req_fe_004 by mia.frontEnd;
    satisfy r_req_fe_005 by mia.frontEnd;
    satisfy r_req_fe_006 by mia.frontEnd;
    satisfy r_req_fe_007 by mia.frontEnd;
    satisfy r_req_fe_008 by mia.frontEnd;
    satisfy r_req_fe_009 by mia.frontEnd;
    satisfy r_req_fe_010 by mia.frontEnd;
    satisfy r_req_fe_011 by mia.frontEnd;
    satisfy r_req_fe_012 by mia.frontEnd;
    satisfy r_req_fe_013 by mia.frontEnd;
    satisfy r_req_fe_014 by mia.frontEnd;
    satisfy r_req_fe_015 by mia.frontEnd;
    satisfy r_req_fe_016 by mia.frontEnd;
    satisfy r_req_fe_017 by mia.frontEnd;
    satisfy r_req_fe_018 by mia.frontEnd;
    satisfy r_req_fe_019 by mia.frontEnd;
    satisfy r_req_fe_020 by mia.frontEnd;
    satisfy r_req_fe_021 by mia.frontEnd;
    satisfy r_req_fe_022 by mia.frontEnd;
    satisfy r_req_fe_023 by mia.frontEnd;
    satisfy r_req_fe_024 by mia.frontEnd;
    satisfy r_req_fe_025 by mia.frontEnd;
    satisfy r_req_fe_026 by mia.frontEnd;
    satisfy r_req_fe_027 by mia.frontEnd;
    satisfy r_req_fe_028 by mia.frontEnd;
    satisfy r_req_fe_029 by mia.frontEnd;
    satisfy r_req_fe_030 by mia.frontEnd;
    satisfy r_req_fe_031 by mia.frontEnd;
    satisfy r_req_fe_032 by mia.frontEnd;
    satisfy r_req_api_001 by mia.webApp;
    satisfy r_req_api_002 by mia.webApp;
    satisfy r_req_api_003 by mia.webApp;
    satisfy r_req_api_004 by mia.webApp;
    satisfy r_req_api_005 by mia.webApp;
    satisfy r_req_api_006 by mia.webApp;
    satisfy r_req_api_007 by mia.webApp;
    satisfy r_req_api_008 by mia.webApp;
    satisfy r_req_api_009 by mia.webApp;
    satisfy r_req_api_010 by mia.webApp;
    satisfy r_req_api_011 by mia.webApp;
    satisfy r_req_api_012 by mia.webApp;
    satisfy r_req_api_013 by mia.webApp;
    satisfy r_req_api_014 by mia.webApp;
    satisfy r_req_api_015 by mia.webApp;
    satisfy r_req_api_016 by mia.webApp;
    satisfy r_req_api_017 by mia.webApp;
    satisfy r_req_api_018 by mia.webApp;
    satisfy r_req_api_019 by mia.webApp;
    satisfy r_req_api_020 by mia.webApp;
    satisfy r_req_api_021 by mia.webApp;
    satisfy r_req_api_022 by mia.webApp;
    satisfy r_req_api_023 by mia.webApp;
    satisfy r_req_api_024 by mia.webApp;
    satisfy r_req_api_025 by mia.webApp;
    satisfy r_req_api_026 by mia.webApp;
    satisfy r_req_api_027 by mia.webApp;
    satisfy r_req_api_028 by mia.webApp;
    satisfy r_req_api_029 by mia.webApp;
    satisfy r_req_api_030 by mia.webApp;
    satisfy r_req_api_031 by mia.webApp;
    satisfy r_req_api_032 by mia.webApp;
    satisfy r_req_api_033 by mia.webApp;
    satisfy r_req_api_034 by mia.webApp;
    satisfy r_req_api_035 by mia.webApp;
    satisfy r_req_api_036 by mia.webApp;
    satisfy r_req_api_037 by mia.webApp;
    satisfy r_req_api_038 by mia.webApp;
    satisfy r_req_api_051 by mia.webApp;
    satisfy r_req_api_039 by mia.webApp;
    satisfy r_req_api_040 by mia.webApp;
    satisfy r_req_api_041 by mia.webApp;
    satisfy r_req_api_042 by mia.webApp;
    satisfy r_req_api_043 by mia.webApp;
    satisfy r_req_api_044 by mia.webApp;
    satisfy r_req_api_045 by mia.webApp;
    satisfy r_req_api_046 by mia.webApp;
    satisfy r_req_api_047 by mia.webApp;
    satisfy r_req_api_048 by mia.webApp;
    satisfy r_req_api_049 by mia.webApp;
    satisfy r_req_api_050 by mia.webApp;
    satisfy r_req_api_060 by mia.webApp;
    satisfy r_req_api_061 by mia.webApp;
    satisfy r_req_api_062 by mia.webApp;
    satisfy r_req_api_063 by mia.webApp;
    satisfy r_req_api_064 by mia.webApp;
    satisfy r_req_api_065 by mia.webApp;
    satisfy r_req_api_066 by mia.webApp;
    satisfy r_req_api_069 by mia.webApp;
    satisfy r_req_api_070 by mia.webApp;
    satisfy r_req_api_071 by mia.webApp;
    satisfy r_req_api_072 by mia.webApp;
    satisfy r_req_api_073 by mia.webApp;
    satisfy r_req_api_074 by mia.webApp;
    satisfy r_req_api_075 by mia.webApp;
    satisfy r_req_api_076 by mia.webApp;
    satisfy r_req_api_077 by mia.webApp;
    satisfy r_req_api_078 by mia.webApp;
    satisfy r_req_api_067 by mia.webApp;
    satisfy r_req_api_068 by mia.webApp;
    satisfy r_req_api_096 by mia.webApp;
    satisfy r_req_api_097 by mia.webApp;
    satisfy r_req_api_098 by mia.webApp;
    satisfy r_req_api_099 by mia.webApp;
    satisfy r_req_api_100 by mia.webApp;
    satisfy r_req_api_101 by mia.webApp;
    satisfy r_req_api_102 by mia.webApp;
    satisfy r_req_api_103 by mia.webApp;
    satisfy r_req_api_104 by mia.webApp;
    satisfy r_req_cha_001 by mia.conversation;
    satisfy r_req_cha_002 by mia.conversation;
    satisfy r_req_cha_003 by mia.conversation;
    satisfy r_req_cha_004 by mia.conversation;
    satisfy r_req_cha_005 by mia.conversation;
    satisfy r_req_cha_006 by mia.conversation;
    satisfy r_req_cha_007 by mia.conversation;
    satisfy r_req_cha_008 by mia.conversation;
    satisfy r_req_cha_009 by mia.conversation;
    satisfy r_req_cha_010 by mia.conversation;
    satisfy r_req_cha_011 by mia.conversation;
    satisfy r_req_cha_012 by mia.conversation;
    satisfy r_req_cha_013 by mia.conversation;
    satisfy r_req_cha_014 by mia.conversation;
    satisfy r_req_cha_015 by mia.conversation;
    satisfy r_req_cha_016 by mia.conversation;
    satisfy r_req_cha_017 by mia.conversation;
    satisfy r_req_cha_018 by mia.conversation;
    satisfy r_req_cha_019 by mia.conversation;
    satisfy r_req_cha_020 by mia.conversation;
    satisfy r_req_cha_030 by mia.conversation;
    satisfy r_req_cha_031 by mia.conversation;
    satisfy r_req_cha_032 by mia.conversation;
    satisfy r_req_cha_033 by mia.conversation;
    satisfy r_req_cha_034 by mia.conversation;
    satisfy r_req_cha_035 by mia.conversation;
    satisfy r_req_cha_036 by mia.conversation;
    satisfy r_req_cha_040 by mia.conversation;
    satisfy r_req_cha_041 by mia.conversation;
    satisfy r_req_cha_042 by mia.conversation;
    satisfy r_req_cha_043 by mia.conversation;
    satisfy r_req_cha_044 by mia.conversation;
    satisfy r_req_cha_045 by mia.conversation;
    satisfy r_req_cha_046 by mia.conversation;
    satisfy r_req_cha_047 by mia.conversation;
    satisfy r_req_cha_048 by mia.conversation;
    satisfy r_req_cha_049 by mia.conversation;
    satisfy r_req_cha_050 by mia.conversation;
    satisfy r_req_cha_051 by mia.conversation;
    satisfy r_req_cha_052 by mia.conversation;
    satisfy r_req_cha_053 by mia.conversation;
    satisfy r_req_cha_054 by mia.conversation;
    satisfy r_req_cha_055 by mia.conversation;
    satisfy r_req_cha_056 by mia.conversation;
    satisfy r_req_cha_057 by mia.conversation;
    satisfy r_req_cha_058 by mia.conversation;
    satisfy r_req_cha_059 by mia.conversation;
    satisfy r_req_cha_060 by mia.conversation;
    satisfy r_req_cha_061 by mia.conversation;
    satisfy r_req_cha_062 by mia.conversation;
    satisfy r_req_cha_063 by mia.conversation;
    satisfy r_req_cha_064 by mia.conversation;
    satisfy r_req_cha_065 by mia.conversation;
    satisfy r_req_cha_066 by mia.conversation;
    satisfy r_req_cha_067 by mia.conversation;
    satisfy r_req_cha_068 by mia.conversation;
    satisfy r_req_cha_069 by mia.conversation;
    satisfy r_req_cha_070 by mia.conversation;
    satisfy r_req_cha_071 by mia.conversation;
    satisfy r_req_cha_072 by mia.conversation;
    satisfy r_req_cha_073 by mia.conversation;
    satisfy r_req_cha_074 by mia.conversation;
    satisfy r_req_cha_075 by mia.conversation;
    satisfy r_req_wfm_001 by mia.taskRuntime;
    satisfy r_req_wfm_002 by mia.taskRuntime;
    satisfy r_req_wfm_003 by mia.taskRuntime;
    satisfy r_req_wfm_004 by mia.taskRuntime;
    satisfy r_req_wfm_005 by mia.taskRuntime;
    satisfy r_req_wfm_006 by mia.taskRuntime;
    satisfy r_req_wfm_007 by mia.taskRuntime;
    satisfy r_req_wfm_008 by mia.taskRuntime;
    satisfy r_req_wfm_009 by mia.taskRuntime;
    satisfy r_req_wfm_010 by mia.taskRuntime;
    satisfy r_req_wfm_011 by mia.taskRuntime;
    satisfy r_req_wfm_012 by mia.taskRuntime;
    satisfy r_req_wfm_013 by mia.taskRuntime;
    satisfy r_req_wfm_014 by mia.taskRuntime;
    satisfy r_req_wfm_015 by mia.taskRuntime;
    satisfy r_req_wfm_016 by mia.taskRuntime;
    satisfy r_req_wfm_017 by mia.taskRuntime;
    satisfy r_req_wfm_018 by mia.taskRuntime;
    satisfy r_req_wfm_019 by mia.taskRuntime;
    satisfy r_req_wfm_020 by mia.taskRuntime;
    satisfy r_req_wfm_021 by mia.taskRuntime;
    satisfy r_req_wfm_022 by mia.taskRuntime;
    satisfy r_req_wfm_023 by mia.taskRuntime;
    satisfy r_req_wfm_024 by mia.taskRuntime;
    satisfy r_req_wfm_025 by mia.taskRuntime;
    satisfy r_req_wfm_026 by mia.taskRuntime;
    satisfy r_req_wfm_027 by mia.taskRuntime;
    satisfy r_req_wfm_028 by mia.taskRuntime;
    satisfy r_req_wfm_029 by mia.taskRuntime;
    satisfy r_req_wfm_030 by mia.taskRuntime;
    satisfy r_req_wfm_031 by mia.taskRuntime;
    satisfy r_req_wfm_032 by mia.taskRuntime;
    satisfy r_req_wfm_033 by mia.taskRuntime;
    satisfy r_req_wfm_034 by mia.taskRuntime;
    satisfy r_req_wfm_035 by mia.taskRuntime;
    satisfy r_req_wfm_036 by mia.taskRuntime;
    satisfy r_req_wfm_037 by mia.taskRuntime;
    satisfy r_req_wfm_038 by mia.taskRuntime;
    satisfy r_req_wfm_039 by mia.taskRuntime;
    satisfy r_req_wfm_040 by mia.taskRuntime;
    satisfy r_req_wfm_041 by mia.taskRuntime;
    satisfy r_req_wfm_042 by mia.taskRuntime;
    satisfy r_req_wfm_043 by mia.taskRuntime;
    satisfy r_req_wfm_044 by mia.taskRuntime;
    satisfy r_req_wfm_045 by mia.taskRuntime;
    satisfy r_req_wfm_046 by mia.taskRuntime;
    satisfy r_req_wfm_047 by mia.taskRuntime;
    satisfy r_req_wfm_048 by mia.taskRuntime;
    satisfy r_req_wfm_049 by mia.taskRuntime;
    satisfy r_req_wfm_050 by mia.taskRuntime;
    satisfy r_req_wfm_051 by mia.taskRuntime;
    satisfy r_req_wfm_052 by mia.taskRuntime;
    satisfy r_req_wfm_053 by mia.taskRuntime;
    satisfy r_req_wfm_054 by mia.taskRuntime;
    satisfy r_req_wfm_055 by mia.taskRuntime;
    satisfy r_req_wfm_056 by mia.taskRuntime;
    satisfy r_req_wfm_090 by mia.taskRuntime;
    satisfy r_req_wfm_091 by mia.taskRuntime;
    satisfy r_req_wfm_092 by mia.taskRuntime;
    satisfy r_req_wfm_093 by mia.taskRuntime;
    satisfy r_req_wfm_094 by mia.taskRuntime;
    satisfy r_req_wfm_095 by mia.taskRuntime;
    satisfy r_req_wfm_057 by mia.taskRuntime;
    satisfy r_req_wfm_058 by mia.taskRuntime;
    satisfy r_req_wfm_059 by mia.taskRuntime;
    satisfy r_req_wfm_060 by mia.taskRuntime;
    satisfy r_req_wfm_061 by mia.taskRuntime;
    satisfy r_req_wfm_062 by mia.taskRuntime;
    satisfy r_req_wfm_063 by mia.taskRuntime;
    satisfy r_req_wfm_064 by mia.taskRuntime;
    satisfy r_req_wfm_065 by mia.taskRuntime;
    satisfy r_req_wfm_066 by mia.taskRuntime;
    satisfy r_req_wfm_067 by mia.taskRuntime;
    satisfy r_req_wfm_068 by mia.taskRuntime;
    satisfy r_req_wfm_069 by mia.taskRuntime;
    satisfy r_req_wfm_070 by mia.taskRuntime;
    satisfy r_req_wfm_110 by mia.taskRuntime;
    satisfy r_req_wfm_111 by mia.taskRuntime;
    satisfy r_req_wfm_112 by mia.taskRuntime;
    satisfy r_req_wfm_113 by mia.taskRuntime;
    satisfy r_req_wfm_114 by mia.taskRuntime;
    satisfy r_req_wfm_115 by mia.taskRuntime;
    satisfy r_req_wfm_130 by mia.taskRuntime;
    satisfy r_req_wfm_131 by mia.taskRuntime;
    satisfy r_req_wfm_132 by mia.taskRuntime;
    satisfy r_req_wfm_133 by mia.taskRuntime;
    satisfy r_req_wfm_134 by mia.taskRuntime;
    satisfy r_req_wfm_135 by mia.taskRuntime;
    satisfy r_req_wfm_136 by mia.taskRuntime;
    satisfy r_req_wfm_137 by mia.taskRuntime;
    satisfy r_req_wfm_138 by mia.taskRuntime;
    satisfy r_req_wfm_139 by mia.taskRuntime;
    satisfy r_req_wfm_140 by mia.taskRuntime;
    satisfy r_req_wfm_141 by mia.taskRuntime;
    satisfy r_req_wfm_142 by mia.taskRuntime;
    satisfy r_req_wfm_144 by mia.taskRuntime;
    satisfy r_req_wfm_145 by mia.taskRuntime;
    satisfy r_req_wfm_146 by mia.taskRuntime;
    satisfy r_req_wfm_147 by mia.taskRuntime;
    satisfy r_req_wfm_148 by mia.taskRuntime;
    satisfy r_req_wfm_149 by mia.taskRuntime;
    satisfy r_req_wfm_150 by mia.taskRuntime;
    satisfy r_req_wfm_151 by mia.taskRuntime;
    satisfy r_req_wfm_152 by mia.taskRuntime;
    satisfy r_req_wfm_153 by mia.taskRuntime;
    satisfy r_req_wfm_154 by mia.taskRuntime;
    satisfy r_req_wfm_155 by mia.taskRuntime;
    satisfy r_req_wfm_156 by mia.taskRuntime;
    satisfy r_req_wfm_157 by mia.taskRuntime;
    satisfy r_req_wfm_158 by mia.taskRuntime;
    satisfy r_req_wfm_159 by mia.taskRuntime;
    satisfy r_req_wfm_160 by mia.taskRuntime;
    satisfy r_req_wfm_161 by mia.taskRuntime;
    satisfy r_req_wfm_162 by mia.taskRuntime;
    satisfy r_req_wfm_163 by mia.taskRuntime;
    satisfy r_req_wfm_164 by mia.taskRuntime;
    satisfy r_req_wfm_165 by mia.taskRuntime;
    satisfy r_req_wfm_166 by mia.taskRuntime;
    satisfy r_req_wfm_167 by mia.taskRuntime;
    satisfy r_req_wfm_168 by mia.taskRuntime;
    satisfy r_req_wfm_172 by mia.taskRuntime;
    satisfy r_req_wfm_169 by mia.taskRuntime;
    satisfy r_req_wfm_170 by mia.taskRuntime;
    satisfy r_req_wfm_171 by mia.taskRuntime;
    satisfy r_req_wfm_200 by mia.taskRuntime;
    satisfy r_req_wfm_201 by mia.taskRuntime;
    satisfy r_req_wfm_202 by mia.taskRuntime;
    satisfy r_req_wfm_203 by mia.taskRuntime;
    satisfy r_req_wfm_204 by mia.taskRuntime;
    satisfy r_req_wfm_205 by mia.taskRuntime;
    satisfy r_req_wfm_206 by mia.taskRuntime;
    satisfy r_req_wfm_207 by mia.taskRuntime;
    satisfy r_req_wfm_208 by mia.taskRuntime;
    satisfy r_req_wfm_209 by mia.taskRuntime;
    satisfy r_req_wfm_210 by mia.taskRuntime;
    satisfy r_req_wfm_211 by mia.taskRuntime;
    satisfy r_req_wfm_212 by mia.taskRuntime;
    satisfy r_req_wfm_213 by mia.taskRuntime;
    satisfy r_req_wfm_214 by mia.taskRuntime;
    satisfy r_req_wfm_215 by mia.taskRuntime;
    satisfy r_req_wfm_228 by mia.taskRuntime;
    satisfy r_req_wfm_216 by mia.taskRuntime;
    satisfy r_req_wfm_217 by mia.taskRuntime;
    satisfy r_req_wfm_218 by mia.taskRuntime;
    satisfy r_req_wfm_219 by mia.taskRuntime;
    satisfy r_req_wfm_221 by mia.taskRuntime;
    satisfy r_req_wfm_222 by mia.taskRuntime;
    satisfy r_req_wfm_223 by mia.taskRuntime;
    satisfy r_req_wfm_224 by mia.taskRuntime;
    satisfy r_req_wfm_225 by mia.taskRuntime;
    satisfy r_req_wfm_226 by mia.taskRuntime;
    satisfy r_req_wfm_227 by mia.taskRuntime;
    satisfy r_req_wfm_234 by mia.taskRuntime;
    satisfy r_req_wfm_229 by mia.taskRuntime;
    satisfy r_req_wfm_230 by mia.taskRuntime;
    satisfy r_req_wfm_231 by mia.taskRuntime;
    satisfy r_req_wfm_232 by mia.taskRuntime;
    satisfy r_req_wfm_233 by mia.taskRuntime;
    satisfy r_req_run_001 by mia.taskRuntime;
    satisfy r_req_run_002 by mia.taskRuntime;
    satisfy r_req_run_003 by mia.taskRuntime;
    satisfy r_req_run_004 by mia.taskRuntime;
    satisfy r_req_run_005 by mia.taskRuntime;
    satisfy r_req_run_006 by mia.taskRuntime;
    satisfy r_req_run_007 by mia.taskRuntime;
    satisfy r_req_run_008 by mia.taskRuntime;
    satisfy r_req_run_009 by mia.taskRuntime;
    satisfy r_req_run_010 by mia.taskRuntime;
    satisfy r_req_run_011 by mia.taskRuntime;
    satisfy r_req_run_012 by mia.taskRuntime;
    satisfy r_req_run_013 by mia.taskRuntime;
    satisfy r_req_run_014 by mia.taskRuntime;
    satisfy r_req_run_015 by mia.taskRuntime;
    satisfy r_req_run_016 by mia.taskRuntime;
    satisfy r_req_run_017 by mia.taskRuntime;
    satisfy r_req_run_018 by mia.taskRuntime;
    satisfy r_req_run_019 by mia.taskRuntime;
    satisfy r_req_run_030 by mia.taskRuntime;
    satisfy r_req_run_031 by mia.taskRuntime;
    satisfy r_req_run_032 by mia.taskRuntime;
    satisfy r_req_run_033 by mia.taskRuntime;
    satisfy r_req_run_034 by mia.taskRuntime;
    satisfy r_req_run_035 by mia.taskRuntime;
    satisfy r_req_run_036 by mia.taskRuntime;
    satisfy r_req_run_037 by mia.taskRuntime;
    satisfy r_req_run_038 by mia.taskRuntime;
    satisfy r_req_run_039 by mia.taskRuntime;
    satisfy r_req_run_040 by mia.taskRuntime;
    satisfy r_req_run_041 by mia.taskRuntime;
    satisfy r_req_run_047 by mia.taskRuntime;
    satisfy r_req_run_042 by mia.taskRuntime;
    satisfy r_req_run_043 by mia.taskRuntime;
    satisfy r_req_run_044 by mia.taskRuntime;
    satisfy r_req_run_045 by mia.taskRuntime;
    satisfy r_req_run_046 by mia.taskRuntime;
    satisfy r_req_run_048 by mia.taskRuntime;
    satisfy r_req_run_050 by mia.taskRuntime;
    satisfy r_req_run_051 by mia.taskRuntime;
    satisfy r_req_run_052 by mia.taskRuntime;
    satisfy r_req_run_053 by mia.taskRuntime;
    satisfy r_req_run_054 by mia.conversation;
    satisfy r_req_run_055 by mia.conversation;
    satisfy r_req_run_056 by mia.taskRuntime;
    satisfy r_req_run_057 by mia.taskRuntime;
    satisfy r_req_run_058 by mia.taskRuntime;
    satisfy r_req_run_059 by mia.taskRuntime;
    satisfy r_req_run_060 by mia.taskRuntime;
    satisfy r_req_run_065 by mia.taskRuntime;
    satisfy r_req_run_061 by mia.taskRuntime;
    satisfy r_req_run_062 by mia.taskRuntime;
    satisfy r_req_run_063 by mia.taskRuntime;
    satisfy r_req_run_064 by mia.taskRuntime;
    satisfy r_req_tls_001 by mia.verifier;
    satisfy r_req_tls_002 by mia.verifier;
    satisfy r_req_tls_003 by mia.verifier;
    satisfy r_req_tls_004 by mia.verifier;
    satisfy r_req_tls_005 by mia.verifier;
    satisfy r_req_tls_006 by mia.verifier;
    satisfy r_req_tls_007 by mia.verifier;
    satisfy r_req_tls_008 by mia.verifier;
    satisfy r_req_log_001 by mia.observability;
    satisfy r_req_log_002 by mia.observability;
    satisfy r_req_log_003 by mia.observability;
    satisfy r_req_log_004 by mia.observability;
    satisfy r_req_log_005 by mia.observability;
    satisfy r_req_wfx_001 by mia.taskRuntime;
    satisfy r_req_wfx_002 by mia.taskRuntime;
    satisfy r_req_wfx_003 by mia.taskRuntime;
    satisfy r_req_wfx_004 by mia.taskRuntime;
    satisfy r_req_wfx_005 by mia.taskRuntime;
    satisfy r_req_wfx_006 by mia.taskRuntime;
    satisfy r_req_wfx_007 by mia.taskRuntime;
    satisfy r_req_wfx_008 by mia.taskRuntime;
    satisfy r_req_wfx_009 by mia.taskRuntime;
    satisfy r_req_wfx_010 by mia.taskRuntime;
    satisfy r_req_wfx_011 by mia.taskRuntime;
    satisfy r_req_wfx_012 by mia.taskRuntime;
    satisfy r_req_wfx_013 by mia.taskRuntime;
    satisfy r_req_wfx_014 by mia.taskRuntime;
    satisfy r_req_wfx_015 by mia.taskRuntime;
    satisfy r_req_wfx_016 by mia.taskRuntime;
    satisfy r_req_wfx_017 by mia.taskRuntime;
    satisfy r_req_wfx_018 by mia.taskRuntime;
    satisfy r_req_wfx_019 by mia.taskRuntime;
    satisfy r_req_wfx_020 by mia.taskRuntime;
    satisfy r_req_wfx_021 by mia.taskRuntime;
    satisfy r_req_wfx_022 by mia.taskRuntime;
    satisfy r_req_wfx_023 by mia.taskRuntime;
    satisfy r_req_wfx_024 by mia.taskRuntime;
    satisfy r_req_voi_001 by mia.voice;
    satisfy r_req_voi_002 by mia.voice;
    satisfy r_req_voi_003 by mia.voice;
    satisfy r_req_voi_004 by mia.voice;
    satisfy r_req_be_001 by mia.webApp;
    satisfy r_req_be_002 by mia.webApp;
    satisfy r_req_be_003 by mia.webApp;
    satisfy r_req_be_004 by mia.webApp;
    satisfy r_req_be_005 by mia.webApp;
    satisfy r_req_be_006 by mia.webApp;
    satisfy r_req_be_007 by mia.webApp;
    satisfy r_req_be_008 by mia.webApp;
    satisfy r_req_be_009 by mia.webApp;
    satisfy r_req_be_010 by mia.webApp;
    satisfy r_req_be_011 by mia.webApp;
    satisfy r_req_be_012 by mia.webApp;
    satisfy r_req_be_013 by mia.webApp;
    satisfy r_req_be_014 by mia.webApp;
    satisfy r_req_be_015 by mia.webApp;
    satisfy r_req_be_016 by mia.webApp;
    satisfy r_req_be_017 by mia.webApp;
    satisfy r_req_be_018 by mia.webApp;
    satisfy r_req_be_019 by mia.webApp;
    satisfy r_req_be_020 by mia.webApp;
    satisfy r_req_be_021 by mia.webApp;
    satisfy r_req_be_022 by mia.webApp;
    satisfy r_req_be_023 by mia.webApp;
    satisfy r_req_be_024 by mia.webApp;
    satisfy r_req_be_025 by mia.webApp;
    satisfy r_req_be_026 by mia.webApp;
    satisfy r_req_be_027 by mia.webApp;
    satisfy r_req_be_028 by mia.webApp;
    satisfy r_req_be_029 by mia.webApp;
    satisfy r_req_be_030 by mia.webApp;
    satisfy r_req_be_031 by mia.webApp;
    satisfy r_req_be_032 by mia.webApp;
    satisfy r_req_be_033 by mia.webApp;
    satisfy r_req_be_034 by mia.webApp;
    satisfy r_req_be_035 by mia.webApp;
    satisfy r_req_be_036 by mia.webApp;
    satisfy r_req_be_037 by mia.webApp;
    satisfy r_req_be_038 by mia.webApp;
    satisfy r_req_be_039 by mia.webApp;
    satisfy r_req_be_040 by mia.webApp;
    satisfy r_req_be_041 by mia.webApp;
    satisfy r_req_be_042 by mia.webApp;
    satisfy r_req_be_043 by mia.webApp;
    satisfy r_req_be_044 by mia.webApp;
    satisfy r_req_be_045 by mia.webApp;
    satisfy r_req_be_046 by mia.webApp;
    satisfy r_req_be_047 by mia.webApp;
    satisfy r_req_be_048 by mia.webApp;
    satisfy r_req_be_049 by mia.webApp;
    satisfy r_req_be_050 by mia.webApp;
    satisfy r_req_be_051 by mia.webApp;
    satisfy r_req_be_052 by mia.webApp;
    satisfy r_req_be_053 by mia.webApp;
    satisfy r_req_be_054 by mia.webApp;
    satisfy r_req_be_055 by mia.webApp;
    satisfy r_req_be_056 by mia.webApp;
    satisfy r_req_be_057 by mia.webApp;
    satisfy r_req_be_058 by mia.webApp;
    satisfy r_req_be_059 by mia.webApp;
    satisfy r_req_be_060 by mia.webApp;
    satisfy r_req_be_061 by mia.webApp;
    satisfy r_req_be_062 by mia.webApp;
    satisfy r_req_be_063 by mia.webApp;
    satisfy r_req_be_064 by mia.webApp;
    satisfy r_req_be_065 by mia.webApp;
    satisfy r_req_be_066 by mia.webApp;
    satisfy r_req_be_067 by mia.webApp;
    satisfy r_req_be_068 by mia.webApp;
    satisfy r_req_be_069 by mia.webApp;
    satisfy r_req_be_070 by mia.webApp;
    satisfy r_req_be_071 by mia.webApp;
    satisfy r_req_be_072 by mia.webApp;
    satisfy r_req_be_073 by mia.webApp;
    satisfy r_req_be_074 by mia.webApp;
    satisfy r_req_be_075 by mia.webApp;
    satisfy r_req_be_076 by mia.webApp;
    satisfy r_req_be_078 by mia.webApp;
    satisfy r_req_be_077 by mia.webApp;
    satisfy r_req_sly_001 by mia.persistence;
    satisfy r_req_sly_002 by mia.persistence;
    satisfy r_req_sly_003 by mia.persistence;
    satisfy r_req_sly_004 by mia.persistence;
    satisfy r_req_sly_005 by mia.persistence;
    satisfy r_req_sly_006 by mia.persistence;
    satisfy r_req_sly_007 by mia.persistence;
    satisfy r_req_sly_008 by mia.persistence;
    satisfy r_req_sly_009 by mia.persistence;
    satisfy r_req_sly_010 by mia.persistence;
    satisfy r_req_sly_011 by mia.persistence;
    satisfy r_req_sly_012 by mia.persistence;
    satisfy r_req_sly_013 by mia.persistence;
    satisfy r_req_sly_014 by mia.persistence;
    satisfy r_req_sly_015 by mia.persistence;
    satisfy r_req_sly_016 by mia.persistence;
    satisfy r_req_sly_017 by mia.persistence;
    satisfy r_req_sly_018 by mia.persistence;
    satisfy r_req_sly_019 by mia.persistence;
    satisfy r_req_sly_020 by mia.persistence;
    satisfy r_req_sly_021 by mia.persistence;
    satisfy r_req_sly_022 by mia.persistence;
    satisfy r_req_sly_023 by mia.persistence;
    satisfy r_req_sly_024 by mia.persistence;
    satisfy r_req_sly_025 by mia.persistence;
    satisfy r_req_sly_026 by mia.persistence;
    satisfy r_req_sly_027 by mia.persistence;
    satisfy r_req_sly_028 by mia.persistence;
    satisfy r_req_sly_029 by mia.persistence;
    satisfy r_req_sly_030 by mia.persistence;
    satisfy r_req_sly_031 by mia.persistence;
    satisfy r_req_sly_032 by mia.persistence;
    satisfy r_req_sly_033 by mia.persistence;
    satisfy r_req_sly_034 by mia.persistence;
    satisfy r_req_sly_035 by mia.persistence;
    satisfy r_req_sly_036 by mia.persistence;
    satisfy r_req_sly_037 by mia.persistence;
    satisfy r_req_sly_038 by mia.persistence;
    satisfy r_req_sly_039 by mia.persistence;
    satisfy r_req_sly_040 by mia.persistence;
    satisfy r_req_gtb_001 by mia.persistence;
    satisfy r_req_gtb_002 by mia.persistence;
    satisfy r_req_gtb_003 by mia.persistence;
    satisfy r_req_gtb_004 by mia.persistence;
    satisfy r_req_gtb_005 by mia.persistence;
    satisfy r_req_gtb_006 by mia.persistence;
    satisfy r_req_gtb_007 by mia.persistence;
    satisfy r_req_gtb_008 by mia.persistence;
    satisfy r_req_gtb_009 by mia.persistence;
    satisfy r_req_gtb_010 by mia.persistence;
    satisfy r_req_gtb_011 by mia.persistence;
    satisfy r_req_gtb_012 by mia.persistence;
    satisfy r_req_gtb_013 by mia.persistence;
    satisfy r_req_gtb_014 by mia.persistence;
    satisfy r_req_gtb_015 by mia.persistence;
    satisfy r_req_gtb_016 by mia.persistence;
    satisfy r_req_gtb_017 by mia.persistence;
    satisfy r_req_gtb_018 by mia.persistence;
    satisfy r_req_gtb_019 by mia.persistence;
    satisfy r_req_gtb_020 by mia.persistence;
    satisfy r_req_gtb_021 by mia.persistence;
    satisfy r_req_gtb_022 by mia.persistence;
    satisfy r_req_gtb_023 by mia.persistence;
    satisfy r_req_gtb_024 by mia.persistence;
    satisfy r_req_gtb_025 by mia.persistence;
    satisfy r_req_gtb_026 by mia.persistence;
    satisfy r_req_gtb_027 by mia.persistence;
    satisfy r_req_gtb_028 by mia.persistence;
    satisfy r_req_gtb_029 by mia.persistence;
    satisfy r_req_gtb_030 by mia.persistence;
    satisfy r_req_gtb_031 by mia.persistence;
    satisfy r_req_gtb_032 by mia.persistence;
    satisfy r_req_gtb_033 by mia.persistence;
    satisfy r_req_gtb_034 by mia.persistence;
    satisfy r_req_gtb_035 by mia.persistence;
    satisfy r_req_gtb_036 by mia.persistence;
    satisfy r_req_gtb_037 by mia.persistence;
    satisfy r_req_gtb_038 by mia.persistence;
    satisfy r_req_gtb_039 by mia.persistence;
    satisfy r_req_gtb_040 by mia.persistence;
    satisfy r_req_gtb_041 by mia.persistence;
    satisfy r_req_gtb_042 by mia.persistence;
    satisfy r_req_gtb_043 by mia.persistence;
    satisfy r_req_gtb_044 by mia.persistence;
    satisfy r_req_gtb_045 by mia.persistence;
    satisfy r_req_gtb_046 by mia.persistence;
    satisfy r_req_gtb_047 by mia.persistence;
    satisfy r_req_gtb_048 by mia.persistence;
    satisfy r_req_gtb_049 by mia.persistence;
    satisfy r_req_gtb_050 by mia.persistence;
    satisfy r_req_gtb_051 by mia.persistence;
    satisfy r_req_gtb_052 by mia.persistence;
    satisfy r_req_gtb_053 by mia.persistence;
    satisfy r_req_gtb_054 by mia.persistence;
    satisfy r_req_gtb_055 by mia.persistence;
    satisfy r_req_gtb_056 by mia.persistence;
    satisfy r_req_gtb_057 by mia.persistence;
    satisfy r_req_gtb_058 by mia.persistence;
    satisfy r_req_gtb_059 by mia.persistence;
    satisfy r_req_gtb_060 by mia.persistence;
    satisfy r_req_gtb_061 by mia.persistence;
    satisfy r_req_gtb_062 by mia.persistence;
    satisfy r_req_gtb_063 by mia.persistence;
    satisfy r_req_gtb_064 by mia.persistence;
    satisfy r_req_gtb_065 by mia.persistence;
    satisfy r_req_gtb_066 by mia.persistence;
    satisfy r_req_gtb_067 by mia.persistence;
    satisfy r_req_gtb_068 by mia.persistence;
    satisfy r_req_gtb_069 by mia.persistence;
    satisfy r_req_gtb_070 by mia.persistence;
    satisfy r_req_gtb_071 by mia.persistence;
    satisfy r_req_gtb_072 by mia.persistence;
    satisfy r_req_rtb_001 by mia.persistence;
    satisfy r_req_rtb_002 by mia.persistence;
    satisfy r_req_rtb_003 by mia.persistence;
    satisfy r_req_rtb_004 by mia.persistence;
    satisfy r_req_rtb_005 by mia.persistence;
    satisfy r_req_rtb_006 by mia.persistence;
    satisfy r_req_rtb_007 by mia.persistence;
    satisfy r_req_rtb_008 by mia.persistence;
    satisfy r_req_rtb_009 by mia.persistence;
    satisfy r_req_rtb_010 by mia.persistence;
    satisfy r_req_rtb_011 by mia.persistence;
    satisfy r_req_rtb_040 by mia.persistence;
    satisfy r_req_db_001 by mia.persistence;
    satisfy r_req_db_002 by mia.persistence;
    satisfy r_req_db_003 by mia.persistence;
    satisfy r_req_db_004 by mia.persistence;
    satisfy r_req_db_005 by mia.persistence;
    satisfy r_req_db_006 by mia.persistence;
    satisfy r_req_db_007 by mia.persistence;
    satisfy r_req_db_008 by mia.persistence;
    satisfy r_req_db_009 by mia.persistence;
    satisfy r_req_db_010 by mia.persistence;
    satisfy r_req_db_011 by mia.persistence;
    satisfy r_req_db_012 by mia.persistence;
    satisfy r_req_db_013 by mia.persistence;
    satisfy r_req_db_014 by mia.persistence;
    satisfy r_req_db_015 by mia.persistence;
    satisfy r_req_db_016 by mia.persistence;
    satisfy r_req_db_017 by mia.persistence;
    satisfy r_req_db_018 by mia.persistence;
    satisfy r_req_evl_001 by mia.evaluation;
    satisfy r_req_evl_002 by mia.evaluation;
    satisfy r_req_evl_003 by mia.evaluation;
    satisfy r_req_evl_004 by mia.evaluation;
    satisfy r_req_evl_005 by mia.evaluation;
    satisfy r_req_evl_006 by mia.evaluation;
    satisfy r_req_evl_007 by mia.evaluation;
    satisfy r_req_evl_008 by mia.evaluation;
    satisfy r_req_evl_009 by mia.evaluation;
    satisfy r_req_evl_010 by mia.evaluation;
    satisfy r_req_evl_011 by mia.evaluation;
    satisfy r_req_evl_012 by mia.evaluation;
    satisfy r_req_evl_013 by mia.evaluation;
    satisfy r_req_evl_014 by mia.evaluation;
    satisfy r_req_evl_015 by mia.evaluation;
    satisfy r_req_opr_001 by mia.operation;
    satisfy r_req_opr_002 by mia.operation;
    satisfy r_req_opr_003 by mia.operation;
    satisfy r_req_opr_004 by mia.operation;
    satisfy r_req_opr_005 by mia.operation;
    satisfy r_req_opr_006 by mia.operation;
    satisfy r_req_opr_007 by mia.operation;
    satisfy r_req_opr_008 by mia.operation;
    satisfy r_req_opr_009 by mia.operation;
    satisfy r_req_opr_010 by mia.operation;
    satisfy r_req_opr_011 by mia.operation;
    satisfy r_req_opr_013 by mia.operation;
    satisfy r_req_ops_001 by mia.evaluation;
    satisfy r_req_ops_002 by mia.evaluation;
    satisfy r_req_ops_003 by mia.evaluation;
    satisfy r_req_ops_004 by mia.evaluation;
    satisfy r_req_ops_005 by mia.evaluation;
    satisfy r_req_ops_006 by mia.evaluation;
    satisfy r_req_ops_007 by mia.evaluation;
    satisfy r_req_ops_008 by mia.evaluation;
    satisfy r_req_ops_009 by mia.evaluation;
    satisfy r_req_ops_010 by mia.evaluation;
    satisfy r_req_ops_011 by mia.evaluation;
    satisfy r_req_ops_012 by mia.evaluation;
    satisfy r_req_ops_013 by mia.evaluation;
    satisfy r_req_ops_014 by mia.evaluation;
    satisfy r_req_ops_015 by mia.evaluation;
    satisfy r_req_ops_016 by mia.evaluation;
    satisfy r_req_ops_017 by mia.evaluation;
    satisfy r_req_ops_018 by mia.evaluation;
    satisfy r_req_ops_019 by mia.evaluation;
    satisfy r_req_ops_020 by mia.evaluation;
    satisfy r_req_ga_001 by mia.graphApp;
    satisfy r_req_ga_002 by mia.graphApp;
    satisfy r_req_ga_003 by mia.graphApp;
    satisfy r_req_ga_004 by mia.graphApp;
    satisfy r_req_ga_005 by mia.graphApp;
    satisfy r_req_ga_006 by mia.graphApp;
    satisfy r_req_ga_007 by mia.graphApp;
    satisfy r_req_ga_008 by mia.graphApp;
    satisfy r_req_ga_009 by mia.graphApp;
    satisfy r_req_ga_010 by mia.graphApp;
    satisfy r_req_ga_011 by mia.graphApp;
    satisfy r_req_ga_012 by mia.graphApp;
    satisfy r_req_ga_013 by mia.graphApp;
    satisfy r_req_ga_014 by mia.graphApp;
    satisfy r_req_ga_015 by mia.graphApp;
    satisfy r_req_ga_016 by mia.graphApp;
    satisfy r_req_ga_017 by mia.graphApp;
    satisfy r_req_ga_018 by mia.graphApp;
    satisfy r_req_ga_019 by mia.graphApp;
    satisfy r_req_ga_020 by mia.graphApp;
    satisfy r_req_ga_021 by mia.graphApp;
    satisfy r_req_ga_022 by mia.graphApp;
    satisfy r_req_ga_023 by mia.graphApp;
    satisfy r_req_ga_045 by mia.graphApp;
    satisfy r_req_ga_024 by mia.graphApp;
    satisfy r_req_ga_025 by mia.graphApp;
    satisfy r_req_ga_026 by mia.graphApp;
    satisfy r_req_ga_027 by mia.graphApp;
    satisfy r_req_ga_028 by mia.graphApp;
    satisfy r_req_ga_029 by mia.graphApp;
    satisfy r_req_ga_030 by mia.graphApp;
    satisfy r_req_ga_031 by mia.graphApp;
    satisfy r_req_ga_032 by mia.graphApp;
    satisfy r_req_ga_033 by mia.graphApp;
    satisfy r_req_ga_034 by mia.graphApp;
    satisfy r_req_ga_035 by mia.graphApp;
    satisfy r_req_ga_036 by mia.graphApp;
    satisfy r_req_ga_044 by mia.graphApp;
    satisfy r_req_ga_037 by mia.graphApp;
    satisfy r_req_ga_038 by mia.graphApp;
    satisfy r_req_ga_039 by mia.graphApp;
    satisfy r_req_ga_040 by mia.graphApp;
    satisfy r_req_ga_041 by mia.graphApp;
    satisfy r_req_ga_042 by mia.graphApp;
    satisfy r_req_ga_043 by mia.graphApp;
    satisfy r_req_ga_056 by mia.graphApp;
    satisfy r_req_ga_057 by mia.graphApp;
    satisfy r_req_ga_058 by mia.graphApp;
    satisfy r_req_ga_059 by mia.graphApp;
    satisfy r_req_ga_060 by mia.graphApp;
    satisfy r_req_ga_061 by mia.graphApp;
    satisfy r_req_ga_062 by mia.graphApp;
    satisfy r_req_ga_090 by mia.graphApp;
    satisfy r_req_ga_063 by mia.graphApp;
    satisfy r_req_ga_064 by mia.graphApp;
    satisfy r_req_ga_065 by mia.graphApp;
    satisfy r_req_ga_066 by mia.graphApp;
    satisfy r_req_ga_067 by mia.graphApp;
    satisfy r_req_ga_068 by mia.graphApp;
    satisfy r_req_ga_069 by mia.graphApp;
    satisfy r_req_ga_070 by mia.graphApp;
    satisfy r_req_ga_071 by mia.graphApp;
    satisfy r_req_ga_072 by mia.graphApp;
    satisfy r_req_ga_073 by mia.graphApp;
    satisfy r_req_ga_074 by mia.graphApp;
    satisfy r_req_ga_075 by mia.graphApp;
    satisfy r_req_ga_076 by mia.graphApp;
    satisfy r_req_ga_077 by mia.graphApp;
    satisfy r_req_ga_078 by mia.graphApp;
    satisfy r_req_ga_079 by mia.graphApp;
    satisfy r_req_ga_080 by mia.graphApp;
    satisfy r_req_ga_081 by mia.graphApp;
    satisfy r_req_ga_082 by mia.graphApp;
    satisfy r_req_ga_083 by mia.graphApp;
    satisfy r_req_ga_084 by mia.graphApp;
    satisfy r_req_ga_085 by mia.graphApp;
    satisfy r_req_ga_086 by mia.graphApp;
    satisfy r_req_ga_087 by mia.graphApp;
    satisfy r_req_ga_088 by mia.graphApp;
    satisfy r_req_ga_089 by mia.graphApp;
    satisfy r_req_ga_046 by mia.graphApp;
    satisfy r_req_ga_047 by mia.graphApp;
    satisfy r_req_ga_048 by mia.graphApp;
    satisfy r_req_ga_049 by mia.graphApp;
    satisfy r_req_ga_050 by mia.graphApp;
    satisfy r_req_ga_051 by mia.graphApp;
    satisfy r_req_ga_052 by mia.graphApp;
    satisfy r_req_ga_053 by mia.graphApp;
    satisfy r_req_ga_054 by mia.graphApp;
    satisfy r_req_ga_055 by mia.graphApp;
    satisfy r_req_ga_140 by mia.graphApp;
    satisfy r_req_ga_141 by mia.graphApp;
    satisfy r_req_ga_142 by mia.graphApp;
    satisfy r_req_ga_143 by mia.graphApp;
    satisfy r_req_ga_144 by mia.graphApp;
    satisfy r_req_ga_145 by mia.graphApp;
    satisfy r_req_ga_146 by mia.graphApp;
    satisfy r_req_ga_147 by mia.graphApp;
    satisfy r_req_ga_148 by mia.graphApp;
    satisfy r_req_ga_149 by mia.graphApp;
    satisfy r_req_ga_150 by mia.graphApp;
    satisfy r_req_ga_151 by mia.graphApp;
    satisfy r_req_ga_152 by mia.graphApp;
    satisfy r_req_ga_153 by mia.graphApp;
    satisfy r_req_ga_154 by mia.graphApp;
    satisfy r_req_ga_155 by mia.graphApp;
    satisfy r_req_ga_156 by mia.graphApp;
    satisfy r_req_ga_159 by mia.graphApp;
    satisfy r_req_ga_157 by mia.graphApp;
    satisfy r_req_ga_158 by mia.graphApp;
    satisfy r_req_kok_001 by mia.kokoro;
    satisfy r_req_kok_002 by mia.kokoro;
    satisfy r_req_kok_003 by mia.kokoro;
    satisfy r_req_kok_004 by mia.kokoro;
    satisfy r_req_kok_005 by mia.kokoro;
    satisfy r_req_kok_006 by mia.kokoro;
    satisfy r_req_kok_007 by mia.kokoro;
    satisfy r_req_kok_008 by mia.kokoro;
    satisfy r_req_kok_009 by mia.kokoro;
    satisfy r_req_kok_010 by mia.kokoro;
    satisfy r_req_kok_011 by mia.kokoro;
    satisfy r_req_kok_012 by mia.kokoro;
    satisfy r_req_kok_013 by mia.kokoro;
    satisfy r_req_kok_014 by mia.kokoro;
    satisfy r_req_kok_015 by mia.kokoro;
    satisfy r_req_kok_016 by mia.kokoro;
    satisfy r_req_kok_017 by mia.kokoro;
    satisfy r_req_kok_018 by mia.kokoro;
    satisfy r_req_kok_019 by mia.kokoro;
    satisfy r_req_kok_020 by mia.kokoro;
    satisfy r_req_kok_021 by mia.kokoro;
    satisfy r_req_kok_022 by mia.kokoro;
    satisfy r_req_kok_023 by mia.kokoro;
    satisfy r_req_kok_024 by mia.kokoro;
    satisfy r_req_kok_025 by mia.kokoro;
    satisfy r_req_kok_026 by mia.kokoro.graphWeb;
    satisfy r_req_kok_027 by mia.kokoro.graphWeb;
    satisfy r_req_kok_028 by mia.kokoro.graphWeb;
    satisfy r_req_kok_029 by mia.kokoro.graphWeb;
    satisfy r_req_kok_030 by mia.kokoro.graphWeb;
    satisfy r_req_kok_031 by mia.kokoro;
    satisfy r_req_kok_032 by mia.kokoro;
    satisfy r_req_kok_033 by mia.kokoro;
    satisfy r_req_kok_034 by mia.kokoro;
    satisfy r_req_kok_035 by mia.kokoro;
    satisfy r_req_kok_036 by mia.kokoro;
    satisfy r_req_kok_037 by mia.kokoro;
    satisfy r_req_kok_038 by mia.kokoro;
    satisfy r_req_kok_039 by mia.kokoro;
    satisfy r_req_kok_040 by mia.kokoro;
    satisfy r_req_kok_041 by mia.kokoro;
    satisfy r_req_kok_042 by mia.kokoro;
    satisfy r_req_kok_043 by mia.kokoro;
    satisfy r_req_kok_044 by mia.kokoro;
    satisfy r_req_kok_045 by mia.kokoro;
    satisfy r_req_kok_046 by mia.kokoro;
    satisfy r_req_kok_047 by mia.kokoro;
    satisfy r_req_kok_048 by mia.kokoro;
    satisfy r_req_kok_049 by mia.kokoro;
    satisfy r_req_kok_050 by mia.kokoro;
    satisfy r_req_kok_051 by mia.kokoro;
    satisfy r_req_kok_052 by mia.kokoro;
    satisfy r_req_kok_053 by mia.kokoro;
    satisfy r_req_cgb_001 by mia.contextGraphBuilder;
    satisfy r_req_cgb_002 by mia.contextGraphBuilder;
    satisfy r_req_cgb_003 by mia.contextGraphBuilder;
    satisfy r_req_cgb_004 by mia.contextGraphBuilder;
    satisfy r_req_cgb_050 by mia.contextGraphBuilder;
    satisfy r_req_cgb_005 by mia.contextGraphBuilder;
    satisfy r_req_cgb_006 by mia.contextGraphBuilder;
    satisfy r_req_cgb_007 by mia.contextGraphBuilder;
    satisfy r_req_cgb_008 by mia.contextGraphBuilder;
    satisfy r_req_cgb_009 by mia.contextGraphBuilder;
    satisfy r_req_cgb_010 by mia.contextGraphBuilder;
    satisfy r_req_cgb_011 by mia.contextGraphBuilder;
    satisfy r_req_cgb_012 by mia.contextGraphBuilder;
    satisfy r_req_cgb_013 by mia.contextGraphBuilder;
    satisfy r_req_cgb_044 by mia.contextGraphBuilder;
    satisfy r_req_cgb_014 by mia.contextGraphBuilder;
    satisfy r_req_cgb_015 by mia.contextGraphBuilder;
    satisfy r_req_cgb_016 by mia.contextGraphBuilder;
    satisfy r_req_cgb_017 by mia.contextGraphBuilder;
    satisfy r_req_cgb_018 by mia.contextGraphBuilder;
    satisfy r_req_cgb_048 by mia.contextGraphBuilder;
    satisfy r_req_cgb_049 by mia.contextGraphBuilder;
    satisfy r_req_cgb_019 by mia.contextGraphBuilder;
    satisfy r_req_cgb_020 by mia.contextGraphBuilder;
    satisfy r_req_cgb_021 by mia.contextGraphBuilder;
    satisfy r_req_cgb_022 by mia.contextGraphBuilder;
    satisfy r_req_cgb_023 by mia.contextGraphBuilder;
    satisfy r_req_cgb_024 by mia.contextGraphBuilder;
    satisfy r_req_cgb_025 by mia.contextGraphBuilder;
    satisfy r_req_cgb_026 by mia.contextGraphBuilder;
    satisfy r_req_cgb_027 by mia.contextGraphBuilder;
    satisfy r_req_cgb_028 by mia.contextGraphBuilder;
    satisfy r_req_cgb_029 by mia.contextGraphBuilder;
    satisfy r_req_cgb_030 by mia.contextGraphBuilder;
    satisfy r_req_cgb_031 by mia.contextGraphBuilder;
    satisfy r_req_cgb_032 by mia.contextGraphBuilder;
    satisfy r_req_cgb_033 by mia.contextGraphBuilder;
    satisfy r_req_cgb_034 by mia.contextGraphBuilder;
    satisfy r_req_cgb_035 by mia.contextGraphBuilder;
    satisfy r_req_cgb_036 by mia.contextGraphBuilder;
    satisfy r_req_cgb_037 by mia.contextGraphBuilder;
    satisfy r_req_cgb_038 by mia.contextGraphBuilder;
    satisfy r_req_cgb_039 by mia.contextGraphBuilder;
    satisfy r_req_cgb_040 by mia.contextGraphBuilder;
    satisfy r_req_cgb_041 by mia.contextGraphBuilder;
    satisfy r_req_cgb_042 by mia.contextGraphBuilder;
    satisfy r_req_cgb_043 by mia.contextGraphBuilder;
    satisfy r_req_ga_200 by mia.graphApp;
    satisfy r_req_ga_201 by mia.graphApp;
    satisfy r_req_ga_202 by mia.graphApp;
    satisfy r_req_ga_203 by mia.graphApp;
    satisfy r_req_ga_204 by mia.graphApp;
    satisfy r_req_ga_205 by mia.graphApp;
    satisfy r_req_ga_206 by mia.graphApp;
    satisfy r_req_ga_207 by mia.graphApp;
    satisfy r_req_ga_208 by mia.graphApp;
    satisfy r_req_ga_209 by mia.graphApp;
    satisfy r_req_ga_210 by mia.graphApp;
    satisfy r_req_ga_211 by mia.graphApp;
    satisfy r_req_api_090 by mia.webApp;
    satisfy r_req_api_091 by mia.webApp;
    satisfy r_req_api_092 by mia.webApp;
    satisfy r_req_api_093 by mia.webApp;
    satisfy r_req_api_094 by mia.webApp;
    satisfy r_req_api_095 by mia.webApp;
    satisfy r_req_ctq_001 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_002 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_003 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_004 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_005 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_006 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_007 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_008 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_009 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_010 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_011 by mia.evaluation.reviewComparison.coverageJudge;
    satisfy r_req_ctq_012 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_013 by mia.evaluation.reviewComparison.pairJudge;
    satisfy r_req_ctq_014 by mia.evaluation.reviewComparison.coverageJudge;
    satisfy r_req_ctq_015 by mia.evaluation.reviewComparison.coverageJudge;
    satisfy r_req_ctq_016 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_017 by mia.evaluation.reviewComparison.coverageJudge;
    satisfy r_req_ctq_033 by mia.evaluation.reviewComparison.coverageJudge;
    satisfy r_req_ctq_018 by mia.evaluation.reviewComparison.coverageJudge;
    satisfy r_req_ctq_019 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_020 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_021 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_022 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_023 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_024 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_025 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_026 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_027 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_028 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_029 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_030 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_031 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_032 by mia.evaluation.reviewComparison;
    satisfy r_req_ctq_054 by mia.taskRuntime.keywordStep;
    satisfy r_req_ctq_034 by mia.taskRuntime.searchStep;
    satisfy r_req_ctq_035 by mia.taskRuntime.searchStep;
    satisfy r_req_ctq_036 by mia.taskRuntime.searchStep;
    satisfy r_req_ctq_037 by mia.taskRuntime.snowballStep;
    satisfy r_req_ctq_038 by mia.taskRuntime.snowballStep;
    satisfy r_req_ctq_039 by mia.taskRuntime.snowballStep;
    satisfy r_req_ctq_040 by mia.taskRuntime.orderStep;
    satisfy r_req_ctq_041 by mia.taskRuntime.orderStep;
    satisfy r_req_ctq_042 by mia.taskRuntime;
    satisfy r_req_ctq_043 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_044 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_055 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_056 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_045 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_046 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_047 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_048 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_049 by mia.taskRuntime.readStep;
    satisfy r_req_ctq_050 by mia.taskRuntime.openAlexAccess;
    satisfy r_req_ctq_051 by mia.taskRuntime.openAlexAccess;
    satisfy r_req_ctq_052 by mia.taskRuntime.openAlexAccess;
    satisfy r_req_ctq_053 by mia.taskRuntime.searchStep;
    satisfy r_req_api_105 by mia.webApp;
    satisfy r_req_api_106 by mia.webApp;
    satisfy r_req_api_107 by mia.webApp;
    satisfy r_req_api_108 by mia.webApp;
    satisfy r_req_api_109 by mia.webApp;
    satisfy r_req_api_110 by mia.webApp;
    satisfy r_req_ga_212 by mia.graphApp;
    satisfy r_req_ga_213 by mia.graphApp;
    satisfy r_req_ga_214 by mia.graphApp;
    satisfy r_req_ga_223 by mia.graphApp;
    satisfy r_req_api_111 by mia.webApp;
    satisfy r_req_api_112 by mia.webApp;
    satisfy r_req_ga_215 by mia.graphApp;
    satisfy r_req_ga_216 by mia.graphApp;
    satisfy r_req_ga_217 by mia.graphApp;
    satisfy r_req_ga_218 by mia.graphApp;
    satisfy r_req_ga_219 by mia.graphApp;
    satisfy r_req_ga_220 by mia.graphApp;
    satisfy r_req_ga_221 by mia.graphApp;
    satisfy r_req_ga_222 by mia.graphApp;
    satisfy r_req_deps_001 by mia;
    satisfy r_req_deps_002 by mia.frontEnd;
    satisfy r_req_deps_003 by mia.frontEnd;
    satisfy r_req_deps_004 by mia.frontEnd;
    satisfy r_req_deps_005 by mia.frontEnd;
    satisfy r_req_deps_006 by mia;
    satisfy r_req_deps_007 by mia;
    satisfy r_req_deps_008 by mia;
    satisfy r_req_deps_009 by mia;
    satisfy r_req_deps_010 by mia;
    satisfy r_req_deps_011 by mia;
    satisfy r_req_deps_012 by mia;
    satisfy r_req_deps_013 by mia;
    satisfy r_req_deps_014 by mia;
    satisfy r_req_deps_015 by mia;
    satisfy r_req_deps_016 by mia;
    satisfy r_req_deps_017 by mia;
    satisfy r_req_deps_018 by mia;
    satisfy r_req_deps_019 by mia;
    satisfy r_req_deps_020 by mia;
    satisfy r_req_deps_021 by mia;
    satisfy r_req_deps_022 by mia;
    satisfy r_req_deps_023 by mia;
    satisfy r_req_deps_024 by mia;
    satisfy r_req_deps_025 by mia;
    satisfy r_req_deps_026 by mia;
    satisfy r_req_code_001 by mia.taskRuntime;
    satisfy r_req_code_002 by mia.taskRuntime;
    satisfy r_req_code_003 by mia.taskRuntime;
    satisfy r_req_code_004 by mia.taskRuntime;
    satisfy r_req_code_005 by mia.taskRuntime;
    satisfy r_req_code_006 by mia.taskRuntime;
    satisfy r_req_code_007 by mia.taskRuntime;
    satisfy r_req_code_008 by mia.taskRuntime;
    satisfy r_req_code_009 by mia.taskRuntime;
    satisfy r_req_code_010 by mia.taskRuntime;
    satisfy r_req_code_011 by mia.taskRuntime;
    satisfy r_req_code_012 by mia.taskRuntime;
    satisfy r_req_code_013 by mia.taskRuntime;
    satisfy r_req_code_014 by mia.taskRuntime;
    satisfy r_req_code_015 by mia.taskRuntime;
    satisfy r_req_code_016 by mia.taskRuntime;
    satisfy r_req_code_017 by mia.webApp;
    satisfy r_req_code_018 by mia.graphApp;
    satisfy r_req_code_019 by mia.persistence;
    satisfy r_req_code_024 by mia.webApp;
    satisfy r_req_code_020 by mia.webApp;
    satisfy r_req_code_021 by mia.webApp;
    satisfy r_req_code_022 by mia.webApp;
    satisfy r_req_code_023 by mia.graphApp;
    satisfy r_req_ga_091 by mia.graphApp;
    satisfy r_req_ga_092 by mia.graphApp;
    satisfy r_req_ga_093 by mia.graphApp;
    satisfy r_req_ga_094 by mia.graphApp;
    satisfy r_req_ga_095 by mia.graphApp;
    satisfy r_req_ga_096 by mia.graphApp;
    satisfy r_req_ga_097 by mia.graphApp;
    satisfy r_req_ga_098 by mia.graphApp;
    satisfy r_req_ga_099 by mia.graphApp;
    satisfy r_req_ga_100 by mia.graphApp;
    satisfy r_req_ga_101 by mia.graphApp;
    satisfy r_req_ga_102 by mia.graphApp;
    satisfy r_req_ga_103 by mia.graphApp;
    satisfy r_req_ga_104 by mia.graphApp;
    satisfy r_req_ga_105 by mia.graphApp;
    satisfy r_req_ga_106 by mia.graphApp;
    satisfy r_req_ga_107 by mia.graphApp;
    satisfy r_req_ga_108 by mia.graphApp;
    satisfy r_req_ga_109 by mia.graphApp;
    satisfy r_req_ga_110 by mia.graphApp;
    satisfy r_req_ga_111 by mia.graphApp;
    satisfy r_req_ga_112 by mia.graphApp;
    satisfy r_req_ga_113 by mia.graphApp;
    satisfy r_req_ga_114 by mia.graphApp;
    satisfy r_req_ga_115 by mia.graphApp;
    satisfy r_req_ga_116 by mia.graphApp;
    satisfy r_req_ga_117 by mia.graphApp;
    satisfy r_req_ga_118 by mia.graphApp;
    satisfy r_req_ga_119 by mia.graphApp;
    satisfy r_req_ga_120 by mia.graphApp;
    satisfy r_req_ga_121 by mia.graphApp;
    satisfy r_req_ga_122 by mia.graphApp;
    satisfy r_req_ga_124 by mia.graphApp;
    satisfy r_req_ga_125 by mia.graphApp;
    satisfy r_req_ga_126 by mia.graphApp;
    satisfy r_req_ga_127 by mia.graphApp;
    satisfy r_req_ga_128 by mia.graphApp;
    satisfy r_req_ga_129 by mia.graphApp;
    satisfy r_req_ga_130 by mia.graphApp;
    satisfy r_req_ga_131 by mia.graphApp;
    satisfy r_req_ga_132 by mia.graphApp;
    satisfy r_req_ga_133 by mia.graphApp;
    satisfy r_req_ga_134 by mia.graphApp;
    satisfy r_req_rcx_001 by mia.persistence;
    satisfy r_req_rcx_002 by mia.persistence;
    satisfy r_req_rcx_003 by mia.persistence;
    satisfy r_req_rcx_004 by mia.graphApp;
    satisfy r_req_rcx_005 by mia.graphApp;
    satisfy r_req_rcx_006 by mia.persistence;
    satisfy r_req_rcx_007 by mia.persistence;
    satisfy r_req_rcx_008 by mia.taskRuntime;
    satisfy r_req_rcx_009 by mia.taskRuntime;
    satisfy r_req_rcx_010 by mia.taskRuntime;
    satisfy r_req_rcx_011 by mia.taskRuntime;
    satisfy r_req_rcx_012 by mia.taskRuntime;
    satisfy r_req_rcx_013 by mia.taskRuntime;
    satisfy r_req_rcx_014 by mia.taskRuntime;
    satisfy r_req_rcx_015 by mia.taskRuntime;
    satisfy r_req_rcx_016 by mia.taskRuntime;
    satisfy r_req_rcx_017 by mia.taskRuntime;
    satisfy r_req_rcx_018 by mia.taskRuntime;
    satisfy r_req_rcx_019 by mia.taskRuntime;
    satisfy r_req_rcx_020 by mia.taskRuntime;
    satisfy r_req_rcx_021 by mia.taskRuntime;
    satisfy r_req_rcx_022 by mia.taskRuntime;
    satisfy r_req_rcx_023 by mia.taskRuntime;
    satisfy r_req_rcx_024 by mia.taskRuntime;
    satisfy r_req_rcx_025 by mia.taskRuntime;
    satisfy r_req_rcx_026 by mia.taskRuntime;
    satisfy r_req_rcx_027 by mia.taskRuntime;
    satisfy r_req_rcx_028 by mia.taskRuntime;
    satisfy r_req_rcx_029 by mia.taskRuntime;
    satisfy r_req_rcx_030 by mia.persistence;
    satisfy r_req_rcx_031 by mia.persistence;
    satisfy r_req_rcx_032 by mia.taskRuntime;
    satisfy r_req_rcx_033 by mia.taskRuntime;
    satisfy r_req_rcx_034 by mia.taskRuntime;
    allocate r_req_clv_001 to mia.frontEnd;
    allocate r_req_clv_002 to mia.frontEnd;
    allocate r_req_clv_003 to mia.frontEnd;
    allocate r_req_clv_004 to mia.frontEnd;
    allocate r_req_clv_005 to mia.frontEnd;
    allocate r_req_clv_006 to mia.frontEnd;
    allocate r_req_clv_007 to mia.frontEnd;
    allocate r_req_clv_008 to mia.frontEnd;
    allocate r_req_clv_009 to mia.frontEnd;
    allocate r_req_clv_010 to mia.frontEnd;
    allocate r_req_clv_011 to mia.frontEnd;
    allocate r_req_clv_012 to mia.frontEnd;
    allocate r_req_clv_013 to mia.frontEnd;
    allocate r_req_clv_014 to mia.frontEnd;
    allocate r_req_clv_015 to mia.frontEnd;
    allocate r_req_clv_016 to mia.frontEnd;
    allocate r_req_clv_017 to mia.frontEnd;
    allocate r_req_clv_018 to mia.frontEnd;
    allocate r_req_clv_019 to mia.frontEnd;
    allocate r_req_clv_020 to mia.frontEnd;
    allocate r_req_clv_021 to mia.frontEnd;
    allocate r_req_clv_022 to mia.frontEnd;
    allocate r_req_clv_023 to mia.frontEnd;
    allocate r_req_clv_024 to mia.frontEnd;
    allocate r_req_clv_030 to mia.frontEnd;
    allocate r_req_clv_031 to mia.frontEnd;
    allocate r_req_clv_032 to mia.frontEnd;
    allocate r_req_clv_033 to mia.frontEnd;
    allocate r_req_clv_034 to mia.frontEnd;
    allocate r_req_clv_035 to mia.frontEnd;
    allocate r_req_clv_036 to mia.frontEnd;
    allocate r_req_clv_037 to mia.frontEnd;
    allocate r_req_clv_038 to mia.frontEnd;
    allocate r_req_clv_039 to mia.frontEnd;
    allocate r_req_clv_040 to mia.frontEnd;
    allocate r_req_clv_041 to mia.frontEnd;
    allocate r_req_clv_042 to mia.frontEnd;
    allocate r_req_clv_043 to mia.frontEnd;
    allocate r_req_clv_044 to mia.frontEnd;
    allocate r_req_clv_045 to mia.frontEnd;
    allocate r_req_clv_046 to mia.frontEnd;
    allocate r_req_clv_047 to mia.frontEnd;
    allocate r_req_clv_048 to mia.frontEnd;
    allocate r_req_clv_049 to mia.frontEnd;
    allocate r_req_clv_050 to mia.frontEnd;
    allocate r_req_clv_051 to mia.frontEnd;
    allocate r_req_clv_052 to mia.frontEnd;
    allocate r_req_clv_053 to mia.frontEnd;
    allocate r_req_clv_054 to mia.frontEnd;
    allocate r_req_clv_055 to mia.frontEnd;
    allocate r_req_chv_001 to mia.frontEnd;
    allocate r_req_chv_002 to mia.frontEnd;
    allocate r_req_chv_003 to mia.frontEnd;
    allocate r_req_chv_004 to mia.frontEnd;
    allocate r_req_chv_005 to mia.frontEnd;
    allocate r_req_chv_006 to mia.frontEnd;
    allocate r_req_chv_007 to mia.frontEnd;
    allocate r_req_chv_008 to mia.frontEnd;
    allocate r_req_chv_009 to mia.frontEnd;
    allocate r_req_chv_010 to mia.frontEnd;
    allocate r_req_chv_011 to mia.frontEnd;
    allocate r_req_chv_012 to mia.frontEnd;
    allocate r_req_chv_013 to mia.frontEnd;
    allocate r_req_chv_014 to mia.frontEnd;
    allocate r_req_vpb_001 to mia.frontEnd;
    allocate r_req_vpb_002 to mia.frontEnd;
    allocate r_req_vpb_003 to mia.frontEnd;
    allocate r_req_vpb_004 to mia.frontEnd;
    allocate r_req_vpb_005 to mia.frontEnd;
    allocate r_req_vpb_006 to mia.frontEnd;
    allocate r_req_fe_001 to mia.frontEnd;
    allocate r_req_fe_002 to mia.frontEnd;
    allocate r_req_fe_003 to mia.frontEnd;
    allocate r_req_fe_004 to mia.frontEnd;
    allocate r_req_fe_005 to mia.frontEnd;
    allocate r_req_fe_006 to mia.frontEnd;
    allocate r_req_fe_007 to mia.frontEnd;
    allocate r_req_fe_008 to mia.frontEnd;
    allocate r_req_fe_009 to mia.frontEnd;
    allocate r_req_fe_010 to mia.frontEnd;
    allocate r_req_fe_011 to mia.frontEnd;
    allocate r_req_fe_012 to mia.frontEnd;
    allocate r_req_fe_013 to mia.frontEnd;
    allocate r_req_fe_014 to mia.frontEnd;
    allocate r_req_fe_015 to mia.frontEnd;
    allocate r_req_fe_016 to mia.frontEnd;
    allocate r_req_fe_017 to mia.frontEnd;
    allocate r_req_fe_018 to mia.frontEnd;
    allocate r_req_fe_019 to mia.frontEnd;
    allocate r_req_fe_020 to mia.frontEnd;
    allocate r_req_fe_021 to mia.frontEnd;
    allocate r_req_fe_022 to mia.frontEnd;
    allocate r_req_fe_023 to mia.frontEnd;
    allocate r_req_fe_024 to mia.frontEnd;
    allocate r_req_fe_025 to mia.frontEnd;
    allocate r_req_fe_026 to mia.frontEnd;
    allocate r_req_fe_027 to mia.frontEnd;
    allocate r_req_fe_028 to mia.frontEnd;
    allocate r_req_fe_029 to mia.frontEnd;
    allocate r_req_fe_030 to mia.frontEnd;
    allocate r_req_fe_031 to mia.frontEnd;
    allocate r_req_fe_032 to mia.frontEnd;
    allocate r_req_api_001 to mia.webApp;
    allocate r_req_api_002 to mia.webApp;
    allocate r_req_api_003 to mia.webApp;
    allocate r_req_api_004 to mia.webApp;
    allocate r_req_api_005 to mia.webApp;
    allocate r_req_api_006 to mia.webApp;
    allocate r_req_api_007 to mia.webApp;
    allocate r_req_api_008 to mia.webApp;
    allocate r_req_api_009 to mia.webApp;
    allocate r_req_api_010 to mia.webApp;
    allocate r_req_api_011 to mia.webApp;
    allocate r_req_api_012 to mia.webApp;
    allocate r_req_api_013 to mia.webApp;
    allocate r_req_api_014 to mia.webApp;
    allocate r_req_api_015 to mia.webApp;
    allocate r_req_api_016 to mia.webApp;
    allocate r_req_api_017 to mia.webApp;
    allocate r_req_api_018 to mia.webApp;
    allocate r_req_api_019 to mia.webApp;
    allocate r_req_api_020 to mia.webApp;
    allocate r_req_api_021 to mia.webApp;
    allocate r_req_api_022 to mia.webApp;
    allocate r_req_api_023 to mia.webApp;
    allocate r_req_api_024 to mia.webApp;
    allocate r_req_api_025 to mia.webApp;
    allocate r_req_api_026 to mia.webApp;
    allocate r_req_api_027 to mia.webApp;
    allocate r_req_api_028 to mia.webApp;
    allocate r_req_api_029 to mia.webApp;
    allocate r_req_api_030 to mia.webApp;
    allocate r_req_api_031 to mia.webApp;
    allocate r_req_api_032 to mia.webApp;
    allocate r_req_api_033 to mia.webApp;
    allocate r_req_api_034 to mia.webApp;
    allocate r_req_api_035 to mia.webApp;
    allocate r_req_api_036 to mia.webApp;
    allocate r_req_api_037 to mia.webApp;
    allocate r_req_api_038 to mia.webApp;
    allocate r_req_api_051 to mia.webApp;
    allocate r_req_api_039 to mia.webApp;
    allocate r_req_api_040 to mia.webApp;
    allocate r_req_api_041 to mia.webApp;
    allocate r_req_api_042 to mia.webApp;
    allocate r_req_api_043 to mia.webApp;
    allocate r_req_api_044 to mia.webApp;
    allocate r_req_api_045 to mia.webApp;
    allocate r_req_api_046 to mia.webApp;
    allocate r_req_api_047 to mia.webApp;
    allocate r_req_api_048 to mia.webApp;
    allocate r_req_api_049 to mia.webApp;
    allocate r_req_api_050 to mia.webApp;
    allocate r_req_api_060 to mia.webApp;
    allocate r_req_api_061 to mia.webApp;
    allocate r_req_api_062 to mia.webApp;
    allocate r_req_api_063 to mia.webApp;
    allocate r_req_api_064 to mia.webApp;
    allocate r_req_api_065 to mia.webApp;
    allocate r_req_api_066 to mia.webApp;
    allocate r_req_api_069 to mia.webApp;
    allocate r_req_api_070 to mia.webApp;
    allocate r_req_api_071 to mia.webApp;
    allocate r_req_api_072 to mia.webApp;
    allocate r_req_api_073 to mia.webApp;
    allocate r_req_api_074 to mia.webApp;
    allocate r_req_api_075 to mia.webApp;
    allocate r_req_api_076 to mia.webApp;
    allocate r_req_api_077 to mia.webApp;
    allocate r_req_api_078 to mia.webApp;
    allocate r_req_api_067 to mia.webApp;
    allocate r_req_api_068 to mia.webApp;
    allocate r_req_api_096 to mia.webApp;
    allocate r_req_api_097 to mia.webApp;
    allocate r_req_api_098 to mia.webApp;
    allocate r_req_api_099 to mia.webApp;
    allocate r_req_api_100 to mia.webApp;
    allocate r_req_api_101 to mia.webApp;
    allocate r_req_api_102 to mia.webApp;
    allocate r_req_api_103 to mia.webApp;
    allocate r_req_api_104 to mia.webApp;
    allocate r_req_cha_001 to mia.conversation;
    allocate r_req_cha_002 to mia.conversation;
    allocate r_req_cha_003 to mia.conversation;
    allocate r_req_cha_004 to mia.conversation;
    allocate r_req_cha_005 to mia.conversation;
    allocate r_req_cha_006 to mia.conversation;
    allocate r_req_cha_007 to mia.conversation;
    allocate r_req_cha_008 to mia.conversation;
    allocate r_req_cha_009 to mia.conversation;
    allocate r_req_cha_010 to mia.conversation;
    allocate r_req_cha_011 to mia.conversation;
    allocate r_req_cha_012 to mia.conversation;
    allocate r_req_cha_013 to mia.conversation;
    allocate r_req_cha_014 to mia.conversation;
    allocate r_req_cha_015 to mia.conversation;
    allocate r_req_cha_016 to mia.conversation;
    allocate r_req_cha_017 to mia.conversation;
    allocate r_req_cha_018 to mia.conversation;
    allocate r_req_cha_019 to mia.conversation;
    allocate r_req_cha_020 to mia.conversation;
    allocate r_req_cha_030 to mia.conversation;
    allocate r_req_cha_031 to mia.conversation;
    allocate r_req_cha_032 to mia.conversation;
    allocate r_req_cha_033 to mia.conversation;
    allocate r_req_cha_034 to mia.conversation;
    allocate r_req_cha_035 to mia.conversation;
    allocate r_req_cha_036 to mia.conversation;
    allocate r_req_cha_040 to mia.conversation;
    allocate r_req_cha_041 to mia.conversation;
    allocate r_req_cha_042 to mia.conversation;
    allocate r_req_cha_043 to mia.conversation;
    allocate r_req_cha_044 to mia.conversation;
    allocate r_req_cha_045 to mia.conversation;
    allocate r_req_cha_046 to mia.conversation;
    allocate r_req_cha_047 to mia.conversation;
    allocate r_req_cha_048 to mia.conversation;
    allocate r_req_cha_049 to mia.conversation;
    allocate r_req_cha_050 to mia.conversation;
    allocate r_req_cha_051 to mia.conversation;
    allocate r_req_cha_052 to mia.conversation;
    allocate r_req_cha_053 to mia.conversation;
    allocate r_req_cha_054 to mia.conversation;
    allocate r_req_cha_055 to mia.conversation;
    allocate r_req_cha_056 to mia.conversation;
    allocate r_req_cha_057 to mia.conversation;
    allocate r_req_cha_058 to mia.conversation;
    allocate r_req_cha_059 to mia.conversation;
    allocate r_req_cha_060 to mia.conversation;
    allocate r_req_cha_061 to mia.conversation;
    allocate r_req_cha_062 to mia.conversation;
    allocate r_req_cha_063 to mia.conversation;
    allocate r_req_cha_064 to mia.conversation;
    allocate r_req_cha_065 to mia.conversation;
    allocate r_req_cha_066 to mia.conversation;
    allocate r_req_cha_067 to mia.conversation;
    allocate r_req_cha_068 to mia.conversation;
    allocate r_req_cha_069 to mia.conversation;
    allocate r_req_cha_070 to mia.conversation;
    allocate r_req_cha_071 to mia.conversation;
    allocate r_req_cha_072 to mia.conversation;
    allocate r_req_cha_073 to mia.conversation;
    allocate r_req_cha_074 to mia.conversation;
    allocate r_req_cha_075 to mia.conversation;
    allocate r_req_wfm_001 to mia.taskRuntime;
    allocate r_req_wfm_002 to mia.taskRuntime;
    allocate r_req_wfm_003 to mia.taskRuntime;
    allocate r_req_wfm_004 to mia.taskRuntime;
    allocate r_req_wfm_005 to mia.taskRuntime;
    allocate r_req_wfm_006 to mia.taskRuntime;
    allocate r_req_wfm_007 to mia.taskRuntime;
    allocate r_req_wfm_008 to mia.taskRuntime;
    allocate r_req_wfm_009 to mia.taskRuntime;
    allocate r_req_wfm_010 to mia.taskRuntime;
    allocate r_req_wfm_011 to mia.taskRuntime;
    allocate r_req_wfm_012 to mia.taskRuntime;
    allocate r_req_wfm_013 to mia.taskRuntime;
    allocate r_req_wfm_014 to mia.taskRuntime;
    allocate r_req_wfm_015 to mia.taskRuntime;
    allocate r_req_wfm_016 to mia.taskRuntime;
    allocate r_req_wfm_017 to mia.taskRuntime;
    allocate r_req_wfm_018 to mia.taskRuntime;
    allocate r_req_wfm_019 to mia.taskRuntime;
    allocate r_req_wfm_020 to mia.taskRuntime;
    allocate r_req_wfm_021 to mia.taskRuntime;
    allocate r_req_wfm_022 to mia.taskRuntime;
    allocate r_req_wfm_023 to mia.taskRuntime;
    allocate r_req_wfm_024 to mia.taskRuntime;
    allocate r_req_wfm_025 to mia.taskRuntime;
    allocate r_req_wfm_026 to mia.taskRuntime;
    allocate r_req_wfm_027 to mia.taskRuntime;
    allocate r_req_wfm_028 to mia.taskRuntime;
    allocate r_req_wfm_029 to mia.taskRuntime;
    allocate r_req_wfm_030 to mia.taskRuntime;
    allocate r_req_wfm_031 to mia.taskRuntime;
    allocate r_req_wfm_032 to mia.taskRuntime;
    allocate r_req_wfm_033 to mia.taskRuntime;
    allocate r_req_wfm_034 to mia.taskRuntime;
    allocate r_req_wfm_035 to mia.taskRuntime;
    allocate r_req_wfm_036 to mia.taskRuntime;
    allocate r_req_wfm_037 to mia.taskRuntime;
    allocate r_req_wfm_038 to mia.taskRuntime;
    allocate r_req_wfm_039 to mia.taskRuntime;
    allocate r_req_wfm_040 to mia.taskRuntime;
    allocate r_req_wfm_041 to mia.taskRuntime;
    allocate r_req_wfm_042 to mia.taskRuntime;
    allocate r_req_wfm_043 to mia.taskRuntime;
    allocate r_req_wfm_044 to mia.taskRuntime;
    allocate r_req_wfm_045 to mia.taskRuntime;
    allocate r_req_wfm_046 to mia.taskRuntime;
    allocate r_req_wfm_047 to mia.taskRuntime;
    allocate r_req_wfm_048 to mia.taskRuntime;
    allocate r_req_wfm_049 to mia.taskRuntime;
    allocate r_req_wfm_050 to mia.taskRuntime;
    allocate r_req_wfm_051 to mia.taskRuntime;
    allocate r_req_wfm_052 to mia.taskRuntime;
    allocate r_req_wfm_053 to mia.taskRuntime;
    allocate r_req_wfm_054 to mia.taskRuntime;
    allocate r_req_wfm_055 to mia.taskRuntime;
    allocate r_req_wfm_056 to mia.taskRuntime;
    allocate r_req_wfm_090 to mia.taskRuntime;
    allocate r_req_wfm_091 to mia.taskRuntime;
    allocate r_req_wfm_092 to mia.taskRuntime;
    allocate r_req_wfm_093 to mia.taskRuntime;
    allocate r_req_wfm_094 to mia.taskRuntime;
    allocate r_req_wfm_095 to mia.taskRuntime;
    allocate r_req_wfm_057 to mia.taskRuntime;
    allocate r_req_wfm_058 to mia.taskRuntime;
    allocate r_req_wfm_059 to mia.taskRuntime;
    allocate r_req_wfm_060 to mia.taskRuntime;
    allocate r_req_wfm_061 to mia.taskRuntime;
    allocate r_req_wfm_062 to mia.taskRuntime;
    allocate r_req_wfm_063 to mia.taskRuntime;
    allocate r_req_wfm_064 to mia.taskRuntime;
    allocate r_req_wfm_065 to mia.taskRuntime;
    allocate r_req_wfm_066 to mia.taskRuntime;
    allocate r_req_wfm_067 to mia.taskRuntime;
    allocate r_req_wfm_068 to mia.taskRuntime;
    allocate r_req_wfm_069 to mia.taskRuntime;
    allocate r_req_wfm_070 to mia.taskRuntime;
    allocate r_req_wfm_110 to mia.taskRuntime;
    allocate r_req_wfm_111 to mia.taskRuntime;
    allocate r_req_wfm_112 to mia.taskRuntime;
    allocate r_req_wfm_113 to mia.taskRuntime;
    allocate r_req_wfm_114 to mia.taskRuntime;
    allocate r_req_wfm_115 to mia.taskRuntime;
    allocate r_req_wfm_130 to mia.taskRuntime;
    allocate r_req_wfm_131 to mia.taskRuntime;
    allocate r_req_wfm_132 to mia.taskRuntime;
    allocate r_req_wfm_133 to mia.taskRuntime;
    allocate r_req_wfm_134 to mia.taskRuntime;
    allocate r_req_wfm_135 to mia.taskRuntime;
    allocate r_req_wfm_136 to mia.taskRuntime;
    allocate r_req_wfm_137 to mia.taskRuntime;
    allocate r_req_wfm_138 to mia.taskRuntime;
    allocate r_req_wfm_139 to mia.taskRuntime;
    allocate r_req_wfm_140 to mia.taskRuntime;
    allocate r_req_wfm_141 to mia.taskRuntime;
    allocate r_req_wfm_142 to mia.taskRuntime;
    allocate r_req_wfm_144 to mia.taskRuntime;
    allocate r_req_wfm_145 to mia.taskRuntime;
    allocate r_req_wfm_146 to mia.taskRuntime;
    allocate r_req_wfm_147 to mia.taskRuntime;
    allocate r_req_wfm_148 to mia.taskRuntime;
    allocate r_req_wfm_149 to mia.taskRuntime;
    allocate r_req_wfm_150 to mia.taskRuntime;
    allocate r_req_wfm_151 to mia.taskRuntime;
    allocate r_req_wfm_152 to mia.taskRuntime;
    allocate r_req_wfm_153 to mia.taskRuntime;
    allocate r_req_wfm_154 to mia.taskRuntime;
    allocate r_req_wfm_155 to mia.taskRuntime;
    allocate r_req_wfm_156 to mia.taskRuntime;
    allocate r_req_wfm_157 to mia.taskRuntime;
    allocate r_req_wfm_158 to mia.taskRuntime;
    allocate r_req_wfm_159 to mia.taskRuntime;
    allocate r_req_wfm_160 to mia.taskRuntime;
    allocate r_req_wfm_161 to mia.taskRuntime;
    allocate r_req_wfm_162 to mia.taskRuntime;
    allocate r_req_wfm_163 to mia.taskRuntime;
    allocate r_req_wfm_164 to mia.taskRuntime;
    allocate r_req_wfm_165 to mia.taskRuntime;
    allocate r_req_wfm_166 to mia.taskRuntime;
    allocate r_req_wfm_167 to mia.taskRuntime;
    allocate r_req_wfm_168 to mia.taskRuntime;
    allocate r_req_wfm_172 to mia.taskRuntime;
    allocate r_req_wfm_169 to mia.taskRuntime;
    allocate r_req_wfm_170 to mia.taskRuntime;
    allocate r_req_wfm_171 to mia.taskRuntime;
    allocate r_req_wfm_200 to mia.taskRuntime;
    allocate r_req_wfm_201 to mia.taskRuntime;
    allocate r_req_wfm_202 to mia.taskRuntime;
    allocate r_req_wfm_203 to mia.taskRuntime;
    allocate r_req_wfm_204 to mia.taskRuntime;
    allocate r_req_wfm_205 to mia.taskRuntime;
    allocate r_req_wfm_206 to mia.taskRuntime;
    allocate r_req_wfm_207 to mia.taskRuntime;
    allocate r_req_wfm_208 to mia.taskRuntime;
    allocate r_req_wfm_209 to mia.taskRuntime;
    allocate r_req_wfm_210 to mia.taskRuntime;
    allocate r_req_wfm_211 to mia.taskRuntime;
    allocate r_req_wfm_212 to mia.taskRuntime;
    allocate r_req_wfm_213 to mia.taskRuntime;
    allocate r_req_wfm_214 to mia.taskRuntime;
    allocate r_req_wfm_215 to mia.taskRuntime;
    allocate r_req_wfm_228 to mia.taskRuntime;
    allocate r_req_wfm_216 to mia.taskRuntime;
    allocate r_req_wfm_217 to mia.taskRuntime;
    allocate r_req_wfm_218 to mia.taskRuntime;
    allocate r_req_wfm_219 to mia.taskRuntime;
    allocate r_req_wfm_221 to mia.taskRuntime;
    allocate r_req_wfm_222 to mia.taskRuntime;
    allocate r_req_wfm_223 to mia.taskRuntime;
    allocate r_req_wfm_224 to mia.taskRuntime;
    allocate r_req_wfm_225 to mia.taskRuntime;
    allocate r_req_wfm_226 to mia.taskRuntime;
    allocate r_req_wfm_227 to mia.taskRuntime;
    allocate r_req_wfm_234 to mia.taskRuntime;
    allocate r_req_wfm_229 to mia.taskRuntime;
    allocate r_req_wfm_230 to mia.taskRuntime;
    allocate r_req_wfm_231 to mia.taskRuntime;
    allocate r_req_wfm_232 to mia.taskRuntime;
    allocate r_req_wfm_233 to mia.taskRuntime;
    allocate r_req_run_001 to mia.taskRuntime;
    allocate r_req_run_002 to mia.taskRuntime;
    allocate r_req_run_003 to mia.taskRuntime;
    allocate r_req_run_004 to mia.taskRuntime;
    allocate r_req_run_005 to mia.taskRuntime;
    allocate r_req_run_006 to mia.taskRuntime;
    allocate r_req_run_007 to mia.taskRuntime;
    allocate r_req_run_008 to mia.taskRuntime;
    allocate r_req_run_009 to mia.taskRuntime;
    allocate r_req_run_010 to mia.taskRuntime;
    allocate r_req_run_011 to mia.taskRuntime;
    allocate r_req_run_012 to mia.taskRuntime;
    allocate r_req_run_013 to mia.taskRuntime;
    allocate r_req_run_014 to mia.taskRuntime;
    allocate r_req_run_015 to mia.taskRuntime;
    allocate r_req_run_016 to mia.taskRuntime;
    allocate r_req_run_017 to mia.taskRuntime;
    allocate r_req_run_018 to mia.taskRuntime;
    allocate r_req_run_019 to mia.taskRuntime;
    allocate r_req_run_030 to mia.taskRuntime;
    allocate r_req_run_031 to mia.taskRuntime;
    allocate r_req_run_032 to mia.taskRuntime;
    allocate r_req_run_033 to mia.taskRuntime;
    allocate r_req_run_034 to mia.taskRuntime;
    allocate r_req_run_035 to mia.taskRuntime;
    allocate r_req_run_036 to mia.taskRuntime;
    allocate r_req_run_037 to mia.taskRuntime;
    allocate r_req_run_038 to mia.taskRuntime;
    allocate r_req_run_039 to mia.taskRuntime;
    allocate r_req_run_040 to mia.taskRuntime;
    allocate r_req_run_041 to mia.taskRuntime;
    allocate r_req_run_047 to mia.taskRuntime;
    allocate r_req_run_042 to mia.taskRuntime;
    allocate r_req_run_043 to mia.taskRuntime;
    allocate r_req_run_044 to mia.taskRuntime;
    allocate r_req_run_045 to mia.taskRuntime;
    allocate r_req_run_046 to mia.taskRuntime;
    allocate r_req_run_048 to mia.taskRuntime;
    allocate r_req_run_050 to mia.taskRuntime;
    allocate r_req_run_051 to mia.taskRuntime;
    allocate r_req_run_052 to mia.taskRuntime;
    allocate r_req_run_053 to mia.taskRuntime;
    allocate r_req_run_054 to mia.conversation;
    allocate r_req_run_055 to mia.conversation;
    allocate r_req_run_056 to mia.taskRuntime;
    allocate r_req_run_057 to mia.taskRuntime;
    allocate r_req_run_058 to mia.taskRuntime;
    allocate r_req_run_059 to mia.taskRuntime;
    allocate r_req_run_060 to mia.taskRuntime;
    allocate r_req_run_065 to mia.taskRuntime;
    allocate r_req_run_061 to mia.taskRuntime;
    allocate r_req_run_062 to mia.taskRuntime;
    allocate r_req_run_063 to mia.taskRuntime;
    allocate r_req_run_064 to mia.taskRuntime;
    allocate r_req_tls_001 to mia.verifier;
    allocate r_req_tls_002 to mia.verifier;
    allocate r_req_tls_003 to mia.verifier;
    allocate r_req_tls_004 to mia.verifier;
    allocate r_req_tls_005 to mia.verifier;
    allocate r_req_tls_006 to mia.verifier;
    allocate r_req_tls_007 to mia.verifier;
    allocate r_req_tls_008 to mia.verifier;
    allocate r_req_log_001 to mia.observability;
    allocate r_req_log_002 to mia.observability;
    allocate r_req_log_003 to mia.observability;
    allocate r_req_log_004 to mia.observability;
    allocate r_req_log_005 to mia.observability;
    allocate r_req_wfx_001 to mia.taskRuntime;
    allocate r_req_wfx_002 to mia.taskRuntime;
    allocate r_req_wfx_003 to mia.taskRuntime;
    allocate r_req_wfx_004 to mia.taskRuntime;
    allocate r_req_wfx_005 to mia.taskRuntime;
    allocate r_req_wfx_006 to mia.taskRuntime;
    allocate r_req_wfx_007 to mia.taskRuntime;
    allocate r_req_wfx_008 to mia.taskRuntime;
    allocate r_req_wfx_009 to mia.taskRuntime;
    allocate r_req_wfx_010 to mia.taskRuntime;
    allocate r_req_wfx_011 to mia.taskRuntime;
    allocate r_req_wfx_012 to mia.taskRuntime;
    allocate r_req_wfx_013 to mia.taskRuntime;
    allocate r_req_wfx_014 to mia.taskRuntime;
    allocate r_req_wfx_015 to mia.taskRuntime;
    allocate r_req_wfx_016 to mia.taskRuntime;
    allocate r_req_wfx_017 to mia.taskRuntime;
    allocate r_req_wfx_018 to mia.taskRuntime;
    allocate r_req_wfx_019 to mia.taskRuntime;
    allocate r_req_wfx_020 to mia.taskRuntime;
    allocate r_req_wfx_021 to mia.taskRuntime;
    allocate r_req_wfx_022 to mia.taskRuntime;
    allocate r_req_wfx_023 to mia.taskRuntime;
    allocate r_req_wfx_024 to mia.taskRuntime;
    allocate r_req_voi_001 to mia.voice;
    allocate r_req_voi_002 to mia.voice;
    allocate r_req_voi_003 to mia.voice;
    allocate r_req_voi_004 to mia.voice;
    allocate r_req_be_001 to mia.webApp;
    allocate r_req_be_002 to mia.webApp;
    allocate r_req_be_003 to mia.webApp;
    allocate r_req_be_004 to mia.webApp;
    allocate r_req_be_005 to mia.webApp;
    allocate r_req_be_006 to mia.webApp;
    allocate r_req_be_007 to mia.webApp;
    allocate r_req_be_008 to mia.webApp;
    allocate r_req_be_009 to mia.webApp;
    allocate r_req_be_010 to mia.webApp;
    allocate r_req_be_011 to mia.webApp;
    allocate r_req_be_012 to mia.webApp;
    allocate r_req_be_013 to mia.webApp;
    allocate r_req_be_014 to mia.webApp;
    allocate r_req_be_015 to mia.webApp;
    allocate r_req_be_016 to mia.webApp;
    allocate r_req_be_017 to mia.webApp;
    allocate r_req_be_018 to mia.webApp;
    allocate r_req_be_019 to mia.webApp;
    allocate r_req_be_020 to mia.webApp;
    allocate r_req_be_021 to mia.webApp;
    allocate r_req_be_022 to mia.webApp;
    allocate r_req_be_023 to mia.webApp;
    allocate r_req_be_024 to mia.webApp;
    allocate r_req_be_025 to mia.webApp;
    allocate r_req_be_026 to mia.webApp;
    allocate r_req_be_027 to mia.webApp;
    allocate r_req_be_028 to mia.webApp;
    allocate r_req_be_029 to mia.webApp;
    allocate r_req_be_030 to mia.webApp;
    allocate r_req_be_031 to mia.webApp;
    allocate r_req_be_032 to mia.webApp;
    allocate r_req_be_033 to mia.webApp;
    allocate r_req_be_034 to mia.webApp;
    allocate r_req_be_035 to mia.webApp;
    allocate r_req_be_036 to mia.webApp;
    allocate r_req_be_037 to mia.webApp;
    allocate r_req_be_038 to mia.webApp;
    allocate r_req_be_039 to mia.webApp;
    allocate r_req_be_040 to mia.webApp;
    allocate r_req_be_041 to mia.webApp;
    allocate r_req_be_042 to mia.webApp;
    allocate r_req_be_043 to mia.webApp;
    allocate r_req_be_044 to mia.webApp;
    allocate r_req_be_045 to mia.webApp;
    allocate r_req_be_046 to mia.webApp;
    allocate r_req_be_047 to mia.webApp;
    allocate r_req_be_048 to mia.webApp;
    allocate r_req_be_049 to mia.webApp;
    allocate r_req_be_050 to mia.webApp;
    allocate r_req_be_051 to mia.webApp;
    allocate r_req_be_052 to mia.webApp;
    allocate r_req_be_053 to mia.webApp;
    allocate r_req_be_054 to mia.webApp;
    allocate r_req_be_055 to mia.webApp;
    allocate r_req_be_056 to mia.webApp;
    allocate r_req_be_057 to mia.webApp;
    allocate r_req_be_058 to mia.webApp;
    allocate r_req_be_059 to mia.webApp;
    allocate r_req_be_060 to mia.webApp;
    allocate r_req_be_061 to mia.webApp;
    allocate r_req_be_062 to mia.webApp;
    allocate r_req_be_063 to mia.webApp;
    allocate r_req_be_064 to mia.webApp;
    allocate r_req_be_065 to mia.webApp;
    allocate r_req_be_066 to mia.webApp;
    allocate r_req_be_067 to mia.webApp;
    allocate r_req_be_068 to mia.webApp;
    allocate r_req_be_069 to mia.webApp;
    allocate r_req_be_070 to mia.webApp;
    allocate r_req_be_071 to mia.webApp;
    allocate r_req_be_072 to mia.webApp;
    allocate r_req_be_073 to mia.webApp;
    allocate r_req_be_074 to mia.webApp;
    allocate r_req_be_075 to mia.webApp;
    allocate r_req_be_076 to mia.webApp;
    allocate r_req_be_078 to mia.webApp;
    allocate r_req_be_077 to mia.webApp;
    allocate r_req_sly_001 to mia.persistence;
    allocate r_req_sly_002 to mia.persistence;
    allocate r_req_sly_003 to mia.persistence;
    allocate r_req_sly_004 to mia.persistence;
    allocate r_req_sly_005 to mia.persistence;
    allocate r_req_sly_006 to mia.persistence;
    allocate r_req_sly_007 to mia.persistence;
    allocate r_req_sly_008 to mia.persistence;
    allocate r_req_sly_009 to mia.persistence;
    allocate r_req_sly_010 to mia.persistence;
    allocate r_req_sly_011 to mia.persistence;
    allocate r_req_sly_012 to mia.persistence;
    allocate r_req_sly_013 to mia.persistence;
    allocate r_req_sly_014 to mia.persistence;
    allocate r_req_sly_015 to mia.persistence;
    allocate r_req_sly_016 to mia.persistence;
    allocate r_req_sly_017 to mia.persistence;
    allocate r_req_sly_018 to mia.persistence;
    allocate r_req_sly_019 to mia.persistence;
    allocate r_req_sly_020 to mia.persistence;
    allocate r_req_sly_021 to mia.persistence;
    allocate r_req_sly_022 to mia.persistence;
    allocate r_req_sly_023 to mia.persistence;
    allocate r_req_sly_024 to mia.persistence;
    allocate r_req_sly_025 to mia.persistence;
    allocate r_req_sly_026 to mia.persistence;
    allocate r_req_sly_027 to mia.persistence;
    allocate r_req_sly_028 to mia.persistence;
    allocate r_req_sly_029 to mia.persistence;
    allocate r_req_sly_030 to mia.persistence;
    allocate r_req_sly_031 to mia.persistence;
    allocate r_req_sly_032 to mia.persistence;
    allocate r_req_sly_033 to mia.persistence;
    allocate r_req_sly_034 to mia.persistence;
    allocate r_req_sly_035 to mia.persistence;
    allocate r_req_sly_036 to mia.persistence;
    allocate r_req_sly_037 to mia.persistence;
    allocate r_req_sly_038 to mia.persistence;
    allocate r_req_sly_039 to mia.persistence;
    allocate r_req_sly_040 to mia.persistence;
    allocate r_req_gtb_001 to mia.persistence;
    allocate r_req_gtb_002 to mia.persistence;
    allocate r_req_gtb_003 to mia.persistence;
    allocate r_req_gtb_004 to mia.persistence;
    allocate r_req_gtb_005 to mia.persistence;
    allocate r_req_gtb_006 to mia.persistence;
    allocate r_req_gtb_007 to mia.persistence;
    allocate r_req_gtb_008 to mia.persistence;
    allocate r_req_gtb_009 to mia.persistence;
    allocate r_req_gtb_010 to mia.persistence;
    allocate r_req_gtb_011 to mia.persistence;
    allocate r_req_gtb_012 to mia.persistence;
    allocate r_req_gtb_013 to mia.persistence;
    allocate r_req_gtb_014 to mia.persistence;
    allocate r_req_gtb_015 to mia.persistence;
    allocate r_req_gtb_016 to mia.persistence;
    allocate r_req_gtb_017 to mia.persistence;
    allocate r_req_gtb_018 to mia.persistence;
    allocate r_req_gtb_019 to mia.persistence;
    allocate r_req_gtb_020 to mia.persistence;
    allocate r_req_gtb_021 to mia.persistence;
    allocate r_req_gtb_022 to mia.persistence;
    allocate r_req_gtb_023 to mia.persistence;
    allocate r_req_gtb_024 to mia.persistence;
    allocate r_req_gtb_025 to mia.persistence;
    allocate r_req_gtb_026 to mia.persistence;
    allocate r_req_gtb_027 to mia.persistence;
    allocate r_req_gtb_028 to mia.persistence;
    allocate r_req_gtb_029 to mia.persistence;
    allocate r_req_gtb_030 to mia.persistence;
    allocate r_req_gtb_031 to mia.persistence;
    allocate r_req_gtb_032 to mia.persistence;
    allocate r_req_gtb_033 to mia.persistence;
    allocate r_req_gtb_034 to mia.persistence;
    allocate r_req_gtb_035 to mia.persistence;
    allocate r_req_gtb_036 to mia.persistence;
    allocate r_req_gtb_037 to mia.persistence;
    allocate r_req_gtb_038 to mia.persistence;
    allocate r_req_gtb_039 to mia.persistence;
    allocate r_req_gtb_040 to mia.persistence;
    allocate r_req_gtb_041 to mia.persistence;
    allocate r_req_gtb_042 to mia.persistence;
    allocate r_req_gtb_043 to mia.persistence;
    allocate r_req_gtb_044 to mia.persistence;
    allocate r_req_gtb_045 to mia.persistence;
    allocate r_req_gtb_046 to mia.persistence;
    allocate r_req_gtb_047 to mia.persistence;
    allocate r_req_gtb_048 to mia.persistence;
    allocate r_req_gtb_049 to mia.persistence;
    allocate r_req_gtb_050 to mia.persistence;
    allocate r_req_gtb_051 to mia.persistence;
    allocate r_req_gtb_052 to mia.persistence;
    allocate r_req_gtb_053 to mia.persistence;
    allocate r_req_gtb_054 to mia.persistence;
    allocate r_req_gtb_055 to mia.persistence;
    allocate r_req_gtb_056 to mia.persistence;
    allocate r_req_gtb_057 to mia.persistence;
    allocate r_req_gtb_058 to mia.persistence;
    allocate r_req_gtb_059 to mia.persistence;
    allocate r_req_gtb_060 to mia.persistence;
    allocate r_req_gtb_061 to mia.persistence;
    allocate r_req_gtb_062 to mia.persistence;
    allocate r_req_gtb_063 to mia.persistence;
    allocate r_req_gtb_064 to mia.persistence;
    allocate r_req_gtb_065 to mia.persistence;
    allocate r_req_gtb_066 to mia.persistence;
    allocate r_req_gtb_067 to mia.persistence;
    allocate r_req_gtb_068 to mia.persistence;
    allocate r_req_gtb_069 to mia.persistence;
    allocate r_req_gtb_070 to mia.persistence;
    allocate r_req_gtb_071 to mia.persistence;
    allocate r_req_gtb_072 to mia.persistence;
    allocate r_req_rtb_001 to mia.persistence;
    allocate r_req_rtb_002 to mia.persistence;
    allocate r_req_rtb_003 to mia.persistence;
    allocate r_req_rtb_004 to mia.persistence;
    allocate r_req_rtb_005 to mia.persistence;
    allocate r_req_rtb_006 to mia.persistence;
    allocate r_req_rtb_007 to mia.persistence;
    allocate r_req_rtb_008 to mia.persistence;
    allocate r_req_rtb_009 to mia.persistence;
    allocate r_req_rtb_010 to mia.persistence;
    allocate r_req_rtb_011 to mia.persistence;
    allocate r_req_rtb_040 to mia.persistence;
    allocate r_req_db_001 to mia.persistence;
    allocate r_req_db_002 to mia.persistence;
    allocate r_req_db_003 to mia.persistence;
    allocate r_req_db_004 to mia.persistence;
    allocate r_req_db_005 to mia.persistence;
    allocate r_req_db_006 to mia.persistence;
    allocate r_req_db_007 to mia.persistence;
    allocate r_req_db_008 to mia.persistence;
    allocate r_req_db_009 to mia.persistence;
    allocate r_req_db_010 to mia.persistence;
    allocate r_req_db_011 to mia.persistence;
    allocate r_req_db_012 to mia.persistence;
    allocate r_req_db_013 to mia.persistence;
    allocate r_req_db_014 to mia.persistence;
    allocate r_req_db_015 to mia.persistence;
    allocate r_req_db_016 to mia.persistence;
    allocate r_req_db_017 to mia.persistence;
    allocate r_req_db_018 to mia.persistence;
    allocate r_req_evl_001 to mia.evaluation;
    allocate r_req_evl_002 to mia.evaluation;
    allocate r_req_evl_003 to mia.evaluation;
    allocate r_req_evl_004 to mia.evaluation;
    allocate r_req_evl_005 to mia.evaluation;
    allocate r_req_evl_006 to mia.evaluation;
    allocate r_req_evl_007 to mia.evaluation;
    allocate r_req_evl_008 to mia.evaluation;
    allocate r_req_evl_009 to mia.evaluation;
    allocate r_req_evl_010 to mia.evaluation;
    allocate r_req_evl_011 to mia.evaluation;
    allocate r_req_evl_012 to mia.evaluation;
    allocate r_req_evl_013 to mia.evaluation;
    allocate r_req_evl_014 to mia.evaluation;
    allocate r_req_evl_015 to mia.evaluation;
    allocate r_req_opr_001 to mia.operation;
    allocate r_req_opr_002 to mia.operation;
    allocate r_req_opr_003 to mia.operation;
    allocate r_req_opr_004 to mia.operation;
    allocate r_req_opr_005 to mia.operation;
    allocate r_req_opr_006 to mia.operation;
    allocate r_req_opr_007 to mia.operation;
    allocate r_req_opr_008 to mia.operation;
    allocate r_req_opr_009 to mia.operation;
    allocate r_req_opr_010 to mia.operation;
    allocate r_req_opr_011 to mia.operation;
    allocate r_req_opr_013 to mia.operation;
    allocate r_req_ops_001 to mia.evaluation;
    allocate r_req_ops_002 to mia.evaluation;
    allocate r_req_ops_003 to mia.evaluation;
    allocate r_req_ops_004 to mia.evaluation;
    allocate r_req_ops_005 to mia.evaluation;
    allocate r_req_ops_006 to mia.evaluation;
    allocate r_req_ops_007 to mia.evaluation;
    allocate r_req_ops_008 to mia.evaluation;
    allocate r_req_ops_009 to mia.evaluation;
    allocate r_req_ops_010 to mia.evaluation;
    allocate r_req_ops_011 to mia.evaluation;
    allocate r_req_ops_012 to mia.evaluation;
    allocate r_req_ops_013 to mia.evaluation;
    allocate r_req_ops_014 to mia.evaluation;
    allocate r_req_ops_015 to mia.evaluation;
    allocate r_req_ops_016 to mia.evaluation;
    allocate r_req_ops_017 to mia.evaluation;
    allocate r_req_ops_018 to mia.evaluation;
    allocate r_req_ops_019 to mia.evaluation;
    allocate r_req_ops_020 to mia.evaluation;
    allocate r_req_ga_001 to mia.graphApp;
    allocate r_req_ga_002 to mia.graphApp;
    allocate r_req_ga_003 to mia.graphApp;
    allocate r_req_ga_004 to mia.graphApp;
    allocate r_req_ga_005 to mia.graphApp;
    allocate r_req_ga_006 to mia.graphApp;
    allocate r_req_ga_007 to mia.graphApp;
    allocate r_req_ga_008 to mia.graphApp;
    allocate r_req_ga_009 to mia.graphApp;
    allocate r_req_ga_010 to mia.graphApp;
    allocate r_req_ga_011 to mia.graphApp;
    allocate r_req_ga_012 to mia.graphApp;
    allocate r_req_ga_013 to mia.graphApp;
    allocate r_req_ga_014 to mia.graphApp;
    allocate r_req_ga_015 to mia.graphApp;
    allocate r_req_ga_016 to mia.graphApp;
    allocate r_req_ga_017 to mia.graphApp;
    allocate r_req_ga_018 to mia.graphApp;
    allocate r_req_ga_019 to mia.graphApp;
    allocate r_req_ga_020 to mia.graphApp;
    allocate r_req_ga_021 to mia.graphApp;
    allocate r_req_ga_022 to mia.graphApp;
    allocate r_req_ga_023 to mia.graphApp;
    allocate r_req_ga_045 to mia.graphApp;
    allocate r_req_ga_024 to mia.graphApp;
    allocate r_req_ga_025 to mia.graphApp;
    allocate r_req_ga_026 to mia.graphApp;
    allocate r_req_ga_027 to mia.graphApp;
    allocate r_req_ga_028 to mia.graphApp;
    allocate r_req_ga_029 to mia.graphApp;
    allocate r_req_ga_030 to mia.graphApp;
    allocate r_req_ga_031 to mia.graphApp;
    allocate r_req_ga_032 to mia.graphApp;
    allocate r_req_ga_033 to mia.graphApp;
    allocate r_req_ga_034 to mia.graphApp;
    allocate r_req_ga_035 to mia.graphApp;
    allocate r_req_ga_036 to mia.graphApp;
    allocate r_req_ga_044 to mia.graphApp;
    allocate r_req_ga_037 to mia.graphApp;
    allocate r_req_ga_038 to mia.graphApp;
    allocate r_req_ga_039 to mia.graphApp;
    allocate r_req_ga_040 to mia.graphApp;
    allocate r_req_ga_041 to mia.graphApp;
    allocate r_req_ga_042 to mia.graphApp;
    allocate r_req_ga_043 to mia.graphApp;
    allocate r_req_ga_056 to mia.graphApp;
    allocate r_req_ga_057 to mia.graphApp;
    allocate r_req_ga_058 to mia.graphApp;
    allocate r_req_ga_059 to mia.graphApp;
    allocate r_req_ga_060 to mia.graphApp;
    allocate r_req_ga_061 to mia.graphApp;
    allocate r_req_ga_062 to mia.graphApp;
    allocate r_req_ga_090 to mia.graphApp;
    allocate r_req_ga_063 to mia.graphApp;
    allocate r_req_ga_064 to mia.graphApp;
    allocate r_req_ga_065 to mia.graphApp;
    allocate r_req_ga_066 to mia.graphApp;
    allocate r_req_ga_067 to mia.graphApp;
    allocate r_req_ga_068 to mia.graphApp;
    allocate r_req_ga_069 to mia.graphApp;
    allocate r_req_ga_070 to mia.graphApp;
    allocate r_req_ga_071 to mia.graphApp;
    allocate r_req_ga_072 to mia.graphApp;
    allocate r_req_ga_073 to mia.graphApp;
    allocate r_req_ga_074 to mia.graphApp;
    allocate r_req_ga_075 to mia.graphApp;
    allocate r_req_ga_076 to mia.graphApp;
    allocate r_req_ga_077 to mia.graphApp;
    allocate r_req_ga_078 to mia.graphApp;
    allocate r_req_ga_079 to mia.graphApp;
    allocate r_req_ga_080 to mia.graphApp;
    allocate r_req_ga_081 to mia.graphApp;
    allocate r_req_ga_082 to mia.graphApp;
    allocate r_req_ga_083 to mia.graphApp;
    allocate r_req_ga_084 to mia.graphApp;
    allocate r_req_ga_085 to mia.graphApp;
    allocate r_req_ga_086 to mia.graphApp;
    allocate r_req_ga_087 to mia.graphApp;
    allocate r_req_ga_088 to mia.graphApp;
    allocate r_req_ga_089 to mia.graphApp;
    allocate r_req_ga_046 to mia.graphApp;
    allocate r_req_ga_047 to mia.graphApp;
    allocate r_req_ga_048 to mia.graphApp;
    allocate r_req_ga_049 to mia.graphApp;
    allocate r_req_ga_050 to mia.graphApp;
    allocate r_req_ga_051 to mia.graphApp;
    allocate r_req_ga_052 to mia.graphApp;
    allocate r_req_ga_053 to mia.graphApp;
    allocate r_req_ga_054 to mia.graphApp;
    allocate r_req_ga_055 to mia.graphApp;
    allocate r_req_ga_140 to mia.graphApp;
    allocate r_req_ga_141 to mia.graphApp;
    allocate r_req_ga_142 to mia.graphApp;
    allocate r_req_ga_143 to mia.graphApp;
    allocate r_req_ga_144 to mia.graphApp;
    allocate r_req_ga_145 to mia.graphApp;
    allocate r_req_ga_146 to mia.graphApp;
    allocate r_req_ga_147 to mia.graphApp;
    allocate r_req_ga_148 to mia.graphApp;
    allocate r_req_ga_149 to mia.graphApp;
    allocate r_req_ga_150 to mia.graphApp;
    allocate r_req_ga_151 to mia.graphApp;
    allocate r_req_ga_152 to mia.graphApp;
    allocate r_req_ga_153 to mia.graphApp;
    allocate r_req_ga_154 to mia.graphApp;
    allocate r_req_ga_155 to mia.graphApp;
    allocate r_req_ga_156 to mia.graphApp;
    allocate r_req_ga_159 to mia.graphApp;
    allocate r_req_ga_157 to mia.graphApp;
    allocate r_req_ga_158 to mia.graphApp;
    allocate r_req_kok_001 to mia.kokoro;
    allocate r_req_kok_002 to mia.kokoro;
    allocate r_req_kok_003 to mia.kokoro;
    allocate r_req_kok_004 to mia.kokoro;
    allocate r_req_kok_005 to mia.kokoro;
    allocate r_req_kok_006 to mia.kokoro;
    allocate r_req_kok_007 to mia.kokoro;
    allocate r_req_kok_008 to mia.kokoro;
    allocate r_req_kok_009 to mia.kokoro;
    allocate r_req_kok_010 to mia.kokoro;
    allocate r_req_kok_011 to mia.kokoro;
    allocate r_req_kok_012 to mia.kokoro;
    allocate r_req_kok_013 to mia.kokoro;
    allocate r_req_kok_014 to mia.kokoro;
    allocate r_req_kok_015 to mia.kokoro;
    allocate r_req_kok_016 to mia.kokoro;
    allocate r_req_kok_017 to mia.kokoro;
    allocate r_req_kok_018 to mia.kokoro;
    allocate r_req_kok_019 to mia.kokoro;
    allocate r_req_kok_020 to mia.kokoro;
    allocate r_req_kok_021 to mia.kokoro;
    allocate r_req_kok_022 to mia.kokoro;
    allocate r_req_kok_023 to mia.kokoro;
    allocate r_req_kok_024 to mia.kokoro;
    allocate r_req_kok_025 to mia.kokoro;
    allocate r_req_kok_026 to mia.kokoro.graphWeb;
    allocate r_req_kok_027 to mia.kokoro.graphWeb;
    allocate r_req_kok_028 to mia.kokoro.graphWeb;
    allocate r_req_kok_029 to mia.kokoro.graphWeb;
    allocate r_req_kok_030 to mia.kokoro.graphWeb;
    allocate r_req_kok_031 to mia.kokoro;
    allocate r_req_kok_032 to mia.kokoro;
    allocate r_req_kok_033 to mia.kokoro;
    allocate r_req_kok_034 to mia.kokoro;
    allocate r_req_kok_035 to mia.kokoro;
    allocate r_req_kok_036 to mia.kokoro;
    allocate r_req_kok_037 to mia.kokoro;
    allocate r_req_kok_038 to mia.kokoro;
    allocate r_req_kok_039 to mia.kokoro;
    allocate r_req_kok_040 to mia.kokoro;
    allocate r_req_kok_041 to mia.kokoro;
    allocate r_req_kok_042 to mia.kokoro;
    allocate r_req_kok_043 to mia.kokoro;
    allocate r_req_kok_044 to mia.kokoro;
    allocate r_req_kok_045 to mia.kokoro;
    allocate r_req_kok_046 to mia.kokoro;
    allocate r_req_kok_047 to mia.kokoro;
    allocate r_req_kok_048 to mia.kokoro;
    allocate r_req_kok_049 to mia.kokoro;
    allocate r_req_kok_050 to mia.kokoro;
    allocate r_req_kok_051 to mia.kokoro;
    allocate r_req_kok_052 to mia.kokoro;
    allocate r_req_kok_053 to mia.kokoro;
    allocate r_req_cgb_001 to mia.contextGraphBuilder;
    allocate r_req_cgb_002 to mia.contextGraphBuilder;
    allocate r_req_cgb_003 to mia.contextGraphBuilder;
    allocate r_req_cgb_004 to mia.contextGraphBuilder;
    allocate r_req_cgb_050 to mia.contextGraphBuilder;
    allocate r_req_cgb_005 to mia.contextGraphBuilder;
    allocate r_req_cgb_006 to mia.contextGraphBuilder;
    allocate r_req_cgb_007 to mia.contextGraphBuilder;
    allocate r_req_cgb_008 to mia.contextGraphBuilder;
    allocate r_req_cgb_009 to mia.contextGraphBuilder;
    allocate r_req_cgb_010 to mia.contextGraphBuilder;
    allocate r_req_cgb_011 to mia.contextGraphBuilder;
    allocate r_req_cgb_012 to mia.contextGraphBuilder;
    allocate r_req_cgb_013 to mia.contextGraphBuilder;
    allocate r_req_cgb_044 to mia.contextGraphBuilder;
    allocate r_req_cgb_014 to mia.contextGraphBuilder;
    allocate r_req_cgb_015 to mia.contextGraphBuilder;
    allocate r_req_cgb_016 to mia.contextGraphBuilder;
    allocate r_req_cgb_017 to mia.contextGraphBuilder;
    allocate r_req_cgb_018 to mia.contextGraphBuilder;
    allocate r_req_cgb_048 to mia.contextGraphBuilder;
    allocate r_req_cgb_049 to mia.contextGraphBuilder;
    allocate r_req_cgb_019 to mia.contextGraphBuilder;
    allocate r_req_cgb_020 to mia.contextGraphBuilder;
    allocate r_req_cgb_021 to mia.contextGraphBuilder;
    allocate r_req_cgb_022 to mia.contextGraphBuilder;
    allocate r_req_cgb_023 to mia.contextGraphBuilder;
    allocate r_req_cgb_024 to mia.contextGraphBuilder;
    allocate r_req_cgb_025 to mia.contextGraphBuilder;
    allocate r_req_cgb_026 to mia.contextGraphBuilder;
    allocate r_req_cgb_027 to mia.contextGraphBuilder;
    allocate r_req_cgb_028 to mia.contextGraphBuilder;
    allocate r_req_cgb_029 to mia.contextGraphBuilder;
    allocate r_req_cgb_030 to mia.contextGraphBuilder;
    allocate r_req_cgb_031 to mia.contextGraphBuilder;
    allocate r_req_cgb_032 to mia.contextGraphBuilder;
    allocate r_req_cgb_033 to mia.contextGraphBuilder;
    allocate r_req_cgb_034 to mia.contextGraphBuilder;
    allocate r_req_cgb_035 to mia.contextGraphBuilder;
    allocate r_req_cgb_036 to mia.contextGraphBuilder;
    allocate r_req_cgb_037 to mia.contextGraphBuilder;
    allocate r_req_cgb_038 to mia.contextGraphBuilder;
    allocate r_req_cgb_039 to mia.contextGraphBuilder;
    allocate r_req_cgb_040 to mia.contextGraphBuilder;
    allocate r_req_cgb_041 to mia.contextGraphBuilder;
    allocate r_req_cgb_042 to mia.contextGraphBuilder;
    allocate r_req_cgb_043 to mia.contextGraphBuilder;
    allocate r_req_ga_200 to mia.graphApp;
    allocate r_req_ga_201 to mia.graphApp;
    allocate r_req_ga_202 to mia.graphApp;
    allocate r_req_ga_203 to mia.graphApp;
    allocate r_req_ga_204 to mia.graphApp;
    allocate r_req_ga_205 to mia.graphApp;
    allocate r_req_ga_206 to mia.graphApp;
    allocate r_req_ga_207 to mia.graphApp;
    allocate r_req_ga_208 to mia.graphApp;
    allocate r_req_ga_209 to mia.graphApp;
    allocate r_req_ga_210 to mia.graphApp;
    allocate r_req_ga_211 to mia.graphApp;
    allocate r_req_api_090 to mia.webApp;
    allocate r_req_api_091 to mia.webApp;
    allocate r_req_api_092 to mia.webApp;
    allocate r_req_api_093 to mia.webApp;
    allocate r_req_api_094 to mia.webApp;
    allocate r_req_api_095 to mia.webApp;
    allocate r_req_ctq_001 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_002 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_003 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_004 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_005 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_006 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_007 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_008 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_009 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_010 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_011 to mia.evaluation.reviewComparison.coverageJudge;
    allocate r_req_ctq_012 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_013 to mia.evaluation.reviewComparison.pairJudge;
    allocate r_req_ctq_014 to mia.evaluation.reviewComparison.coverageJudge;
    allocate r_req_ctq_015 to mia.evaluation.reviewComparison.coverageJudge;
    allocate r_req_ctq_016 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_017 to mia.evaluation.reviewComparison.coverageJudge;
    allocate r_req_ctq_033 to mia.evaluation.reviewComparison.coverageJudge;
    allocate r_req_ctq_018 to mia.evaluation.reviewComparison.coverageJudge;
    allocate r_req_ctq_019 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_020 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_021 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_022 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_023 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_024 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_025 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_026 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_027 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_028 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_029 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_030 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_031 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_032 to mia.evaluation.reviewComparison;
    allocate r_req_ctq_054 to mia.taskRuntime.keywordStep;
    allocate r_req_ctq_034 to mia.taskRuntime.searchStep;
    allocate r_req_ctq_035 to mia.taskRuntime.searchStep;
    allocate r_req_ctq_036 to mia.taskRuntime.searchStep;
    allocate r_req_ctq_037 to mia.taskRuntime.snowballStep;
    allocate r_req_ctq_038 to mia.taskRuntime.snowballStep;
    allocate r_req_ctq_039 to mia.taskRuntime.snowballStep;
    allocate r_req_ctq_040 to mia.taskRuntime.orderStep;
    allocate r_req_ctq_041 to mia.taskRuntime.orderStep;
    allocate r_req_ctq_042 to mia.taskRuntime;
    allocate r_req_ctq_043 to mia.taskRuntime.readStep;
    allocate r_req_ctq_044 to mia.taskRuntime.readStep;
    allocate r_req_ctq_055 to mia.taskRuntime.readStep;
    allocate r_req_ctq_056 to mia.taskRuntime.readStep;
    allocate r_req_ctq_045 to mia.taskRuntime.readStep;
    allocate r_req_ctq_046 to mia.taskRuntime.readStep;
    allocate r_req_ctq_047 to mia.taskRuntime.readStep;
    allocate r_req_ctq_048 to mia.taskRuntime.readStep;
    allocate r_req_ctq_049 to mia.taskRuntime.readStep;
    allocate r_req_ctq_050 to mia.taskRuntime.openAlexAccess;
    allocate r_req_ctq_051 to mia.taskRuntime.openAlexAccess;
    allocate r_req_ctq_052 to mia.taskRuntime.openAlexAccess;
    allocate r_req_ctq_053 to mia.taskRuntime.searchStep;
    allocate r_req_api_105 to mia.webApp;
    allocate r_req_api_106 to mia.webApp;
    allocate r_req_api_107 to mia.webApp;
    allocate r_req_api_108 to mia.webApp;
    allocate r_req_api_109 to mia.webApp;
    allocate r_req_api_110 to mia.webApp;
    allocate r_req_ga_212 to mia.graphApp;
    allocate r_req_ga_213 to mia.graphApp;
    allocate r_req_ga_214 to mia.graphApp;
    allocate r_req_ga_223 to mia.graphApp;
    allocate r_req_api_111 to mia.webApp;
    allocate r_req_api_112 to mia.webApp;
    allocate r_req_ga_215 to mia.graphApp;
    allocate r_req_ga_216 to mia.graphApp;
    allocate r_req_ga_217 to mia.graphApp;
    allocate r_req_ga_218 to mia.graphApp;
    allocate r_req_ga_219 to mia.graphApp;
    allocate r_req_ga_220 to mia.graphApp;
    allocate r_req_ga_221 to mia.graphApp;
    allocate r_req_ga_222 to mia.graphApp;
    allocate r_req_deps_002 to mia.frontEnd;
    allocate r_req_deps_003 to mia.frontEnd;
    allocate r_req_deps_004 to mia.frontEnd;
    allocate r_req_deps_005 to mia.frontEnd;
    allocate r_req_code_001 to mia.taskRuntime;
    allocate r_req_code_002 to mia.taskRuntime;
    allocate r_req_code_003 to mia.taskRuntime;
    allocate r_req_code_004 to mia.taskRuntime;
    allocate r_req_code_005 to mia.taskRuntime;
    allocate r_req_code_006 to mia.taskRuntime;
    allocate r_req_code_007 to mia.taskRuntime;
    allocate r_req_code_008 to mia.taskRuntime;
    allocate r_req_code_009 to mia.taskRuntime;
    allocate r_req_code_010 to mia.taskRuntime;
    allocate r_req_code_011 to mia.taskRuntime;
    allocate r_req_code_012 to mia.taskRuntime;
    allocate r_req_code_013 to mia.taskRuntime;
    allocate r_req_code_014 to mia.taskRuntime;
    allocate r_req_code_015 to mia.taskRuntime;
    allocate r_req_code_016 to mia.taskRuntime;
    allocate r_req_code_017 to mia.webApp;
    allocate r_req_code_018 to mia.graphApp;
    allocate r_req_code_019 to mia.persistence;
    allocate r_req_code_024 to mia.webApp;
    allocate r_req_code_020 to mia.webApp;
    allocate r_req_code_021 to mia.webApp;
    allocate r_req_code_022 to mia.webApp;
    allocate r_req_code_023 to mia.graphApp;
    allocate r_req_ga_091 to mia.graphApp;
    allocate r_req_ga_092 to mia.graphApp;
    allocate r_req_ga_093 to mia.graphApp;
    allocate r_req_ga_094 to mia.graphApp;
    allocate r_req_ga_095 to mia.graphApp;
    allocate r_req_ga_096 to mia.graphApp;
    allocate r_req_ga_097 to mia.graphApp;
    allocate r_req_ga_098 to mia.graphApp;
    allocate r_req_ga_099 to mia.graphApp;
    allocate r_req_ga_100 to mia.graphApp;
    allocate r_req_ga_101 to mia.graphApp;
    allocate r_req_ga_102 to mia.graphApp;
    allocate r_req_ga_103 to mia.graphApp;
    allocate r_req_ga_104 to mia.graphApp;
    allocate r_req_ga_105 to mia.graphApp;
    allocate r_req_ga_106 to mia.graphApp;
    allocate r_req_ga_107 to mia.graphApp;
    allocate r_req_ga_108 to mia.graphApp;
    allocate r_req_ga_109 to mia.graphApp;
    allocate r_req_ga_110 to mia.graphApp;
    allocate r_req_ga_111 to mia.graphApp;
    allocate r_req_ga_112 to mia.graphApp;
    allocate r_req_ga_113 to mia.graphApp;
    allocate r_req_ga_114 to mia.graphApp;
    allocate r_req_ga_115 to mia.graphApp;
    allocate r_req_ga_116 to mia.graphApp;
    allocate r_req_ga_117 to mia.graphApp;
    allocate r_req_ga_118 to mia.graphApp;
    allocate r_req_ga_119 to mia.graphApp;
    allocate r_req_ga_120 to mia.graphApp;
    allocate r_req_ga_121 to mia.graphApp;
    allocate r_req_ga_122 to mia.graphApp;
    allocate r_req_ga_124 to mia.graphApp;
    allocate r_req_ga_125 to mia.graphApp;
    allocate r_req_ga_126 to mia.graphApp;
    allocate r_req_ga_127 to mia.graphApp;
    allocate r_req_ga_128 to mia.graphApp;
    allocate r_req_ga_129 to mia.graphApp;
    allocate r_req_ga_130 to mia.graphApp;
    allocate r_req_ga_131 to mia.graphApp;
    allocate r_req_ga_132 to mia.graphApp;
    allocate r_req_ga_133 to mia.graphApp;
    allocate r_req_ga_134 to mia.graphApp;
    allocate r_req_rcx_001 to mia.persistence;
    allocate r_req_rcx_002 to mia.persistence;
    allocate r_req_rcx_003 to mia.persistence;
    allocate r_req_rcx_004 to mia.graphApp;
    allocate r_req_rcx_005 to mia.graphApp;
    allocate r_req_rcx_006 to mia.persistence;
    allocate r_req_rcx_007 to mia.persistence;
    allocate r_req_rcx_008 to mia.taskRuntime;
    allocate r_req_rcx_009 to mia.taskRuntime;
    allocate r_req_rcx_010 to mia.taskRuntime;
    allocate r_req_rcx_011 to mia.taskRuntime;
    allocate r_req_rcx_012 to mia.taskRuntime;
    allocate r_req_rcx_013 to mia.taskRuntime;
    allocate r_req_rcx_014 to mia.taskRuntime;
    allocate r_req_rcx_015 to mia.taskRuntime;
    allocate r_req_rcx_016 to mia.taskRuntime;
    allocate r_req_rcx_017 to mia.taskRuntime;
    allocate r_req_rcx_018 to mia.taskRuntime;
    allocate r_req_rcx_019 to mia.taskRuntime;
    allocate r_req_rcx_020 to mia.taskRuntime;
    allocate r_req_rcx_021 to mia.taskRuntime;
    allocate r_req_rcx_022 to mia.taskRuntime;
    allocate r_req_rcx_023 to mia.taskRuntime;
    allocate r_req_rcx_024 to mia.taskRuntime;
    allocate r_req_rcx_025 to mia.taskRuntime;
    allocate r_req_rcx_026 to mia.taskRuntime;
    allocate r_req_rcx_027 to mia.taskRuntime;
    allocate r_req_rcx_028 to mia.taskRuntime;
    allocate r_req_rcx_029 to mia.taskRuntime;
    allocate r_req_rcx_030 to mia.persistence;
    allocate r_req_rcx_031 to mia.persistence;
    allocate r_req_rcx_032 to mia.taskRuntime;
    allocate r_req_rcx_033 to mia.taskRuntime;
    allocate r_req_rcx_034 to mia.taskRuntime;

    dependency from r_req_clv_001 to r_req_fe_001;
    dependency from r_req_clv_002 to r_req_fe_002;
    dependency from r_req_clv_003 to r_req_fe_003;
    dependency from r_req_clv_004 to r_req_fe_004;
    dependency from r_req_clv_005 to r_req_fe_005;
    dependency from r_req_clv_006 to r_req_fe_006;
    dependency from r_req_clv_007 to r_req_fe_007;
    dependency from r_req_clv_008 to r_req_fe_014;
    dependency from r_req_clv_009 to r_req_fe_015;
    dependency from r_req_clv_010 to r_req_fe_016;
    dependency from r_req_clv_011 to r_req_fe_018;
    dependency from r_req_clv_012 to r_req_fe_019;
    dependency from r_req_clv_013 to r_req_fe_021;
    dependency from r_req_clv_014 to r_req_fe_022;
    dependency from r_req_clv_015 to r_req_fe_023;
    dependency from r_req_clv_016 to r_req_fe_024;
    dependency from r_req_clv_017 to r_req_fe_026;
    dependency from r_req_clv_018 to r_req_fe_028;
    dependency from r_req_clv_019 to r_req_fe_029;
    dependency from r_req_clv_020 to r_req_fe_030;
    dependency from r_req_clv_021 to r_req_fe_001;
    dependency from r_req_clv_021 to r_req_fe_026;
    dependency from r_req_clv_022 to r_req_fe_031;
    dependency from r_req_clv_023 to r_req_fe_014;
    dependency from r_req_clv_024 to r_req_fe_018;
    dependency from r_req_clv_030 to r_req_fe_032;
    dependency from r_req_clv_031 to r_req_fe_032;
    dependency from r_req_clv_032 to r_req_fe_032;
    dependency from r_req_clv_033 to r_req_fe_032;
    dependency from r_req_clv_034 to r_req_fe_032;
    dependency from r_req_clv_035 to r_req_fe_032;
    dependency from r_req_clv_036 to r_req_fe_032;
    dependency from r_req_clv_037 to r_req_fe_032;
    dependency from r_req_clv_038 to r_req_fe_032;
    dependency from r_req_clv_039 to r_req_fe_032;
    dependency from r_req_clv_040 to r_req_fe_032;
    dependency from r_req_clv_041 to r_req_fe_032;
    dependency from r_req_clv_042 to r_req_fe_032;
    dependency from r_req_clv_043 to r_req_fe_032;
    dependency from r_req_clv_044 to r_req_fe_032;
    dependency from r_req_clv_045 to r_req_fe_032;
    dependency from r_req_clv_046 to r_req_fe_032;
    dependency from r_req_clv_047 to r_req_fe_032;
    dependency from r_req_clv_048 to r_req_fe_032;
    dependency from r_req_clv_049 to r_req_fe_032;
    dependency from r_req_clv_050 to r_req_fe_032;
    dependency from r_req_clv_051 to r_req_fe_032;
    dependency from r_req_clv_052 to r_req_fe_032;
    dependency from r_req_clv_053 to r_req_fe_032;
    dependency from r_req_clv_054 to r_req_fe_032;
    dependency from r_req_clv_055 to r_req_fe_032;
    dependency from r_req_chv_001 to r_req_fe_006;
    dependency from r_req_chv_002 to r_req_fe_008;
    dependency from r_req_chv_003 to r_req_fe_009;
    dependency from r_req_chv_004 to r_req_fe_010;
    dependency from r_req_chv_005 to r_req_fe_015;
    dependency from r_req_chv_006 to r_req_fe_017;
    dependency from r_req_chv_007 to r_req_fe_020;
    dependency from r_req_chv_008 to r_req_fe_021;
    dependency from r_req_chv_009 to r_req_fe_024;
    dependency from r_req_chv_010 to r_req_fe_025;
    dependency from r_req_chv_011 to r_req_fe_026;
    dependency from r_req_chv_012 to r_req_fe_027;
    dependency from r_req_chv_013 to r_req_fe_029;
    dependency from r_req_chv_014 to r_req_fe_030;
    dependency from r_req_vpb_001 to r_req_fe_011;
    dependency from r_req_vpb_002 to r_req_fe_012;
    dependency from r_req_vpb_003 to r_req_fe_013;
    dependency from r_req_vpb_004 to r_req_fe_026;
    dependency from r_req_vpb_005 to r_req_fe_030;
    dependency from r_req_vpb_006 to r_req_fe_012;
    dependency from r_req_fe_001 to fr1;
    dependency from r_req_fe_002 to fr1;
    dependency from r_req_fe_002 to nfr7;
    dependency from r_req_fe_003 to fr1;
    dependency from r_req_fe_004 to fr1;
    dependency from r_req_fe_005 to fr1;
    dependency from r_req_fe_006 to fr2;
    dependency from r_req_fe_007 to fr2;
    dependency from r_req_fe_008 to fr2;
    dependency from r_req_fe_008 to fr23;
    dependency from r_req_fe_009 to fr2;
    dependency from r_req_fe_010 to fr23;
    dependency from r_req_fe_011 to fr3;
    dependency from r_req_fe_012 to fr3;
    dependency from r_req_fe_013 to fr31;
    dependency from r_req_fe_014 to fr4;
    dependency from r_req_fe_015 to fr5;
    dependency from r_req_fe_016 to fr27;
    dependency from r_req_fe_016 to fr29;
    dependency from r_req_fe_017 to fr29;
    dependency from r_req_fe_017 to fr31;
    dependency from r_req_fe_018 to fr28;
    dependency from r_req_fe_018 to fr14;
    dependency from r_req_fe_019 to fr12;
    dependency from r_req_fe_020 to fr24;
    dependency from r_req_fe_021 to fr32;
    dependency from r_req_fe_022 to fr21;
    dependency from r_req_fe_023 to con6;
    dependency from r_req_fe_023 to nfr5;
    dependency from r_req_fe_024 to nfr1;
    dependency from r_req_fe_025 to nfr7;
    dependency from r_req_fe_026 to nfr5;
    dependency from r_req_fe_027 to con4;
    dependency from r_req_fe_027 to nfr6;
    dependency from r_req_fe_028 to con4;
    dependency from r_req_fe_028 to nfr6;
    dependency from r_req_fe_029 to con3;
    dependency from r_req_fe_029 to nfr1;
    dependency from r_req_fe_030 to nfr9;
    dependency from r_req_fe_031 to fr21;
    dependency from r_req_fe_032 to fr46;
    dependency from r_req_api_001 to r_req_be_001;
    dependency from r_req_api_002 to r_req_be_007;
    dependency from r_req_api_003 to r_req_be_008;
    dependency from r_req_api_004 to r_req_be_009;
    dependency from r_req_api_005 to r_req_be_010;
    dependency from r_req_api_006 to r_req_be_011;
    dependency from r_req_api_007 to r_req_be_012;
    dependency from r_req_api_008 to r_req_be_013;
    dependency from r_req_api_009 to r_req_be_014;
    dependency from r_req_api_010 to r_req_be_015;
    dependency from r_req_api_011 to r_req_be_073;
    dependency from r_req_api_012 to r_req_be_074;
    dependency from r_req_api_013 to r_req_be_075;
    dependency from r_req_api_014 to r_req_be_076;
    dependency from r_req_api_015 to if101;
    dependency from r_req_api_016 to if104;
    dependency from r_req_api_017 to r_req_be_077;
    dependency from r_req_api_018 to fr48;
    dependency from r_req_api_019 to fr48;
    dependency from r_req_api_020 to fr48;
    dependency from r_req_api_021 to fr48;
    dependency from r_req_api_022 to fr48;
    dependency from r_req_api_023 to fr48;
    dependency from r_req_api_024 to fr55;
    dependency from r_req_api_025 to fr55;
    dependency from r_req_api_026 to fr49;
    dependency from r_req_api_027 to fr50;
    dependency from r_req_api_028 to fr50;
    dependency from r_req_api_029 to fr54;
    dependency from r_req_api_030 to fr48;
    dependency from r_req_api_031 to fr70;
    dependency from r_req_api_032 to fr70;
    dependency from r_req_api_033 to fr71;
    dependency from r_req_api_034 to fr72;
    dependency from r_req_api_035 to fr70;
    dependency from r_req_api_036 to fr70;
    dependency from r_req_api_037 to fr76;
    dependency from r_req_api_038 to fr76;
    dependency from r_req_api_051 to fr76;
    dependency from r_req_api_039 to fr80;
    dependency from r_req_api_040 to fr81;
    dependency from r_req_api_041 to fr73;
    dependency from r_req_api_042 to fr77;
    dependency from r_req_api_043 to fr52;
    dependency from r_req_api_044 to fr74;
    dependency from r_req_api_045 to nfr12;
    dependency from r_req_api_046 to nfr19;
    dependency from r_req_api_047 to nfr12;
    dependency from r_req_api_048 to fr70;
    dependency from r_req_api_049 to fr48;
    dependency from r_req_api_050 to fr95;
    dependency from r_req_api_066 to nfr16;
    dependency from r_req_api_071 to fr72;
    dependency from r_req_api_071 to fr73;
    dependency from r_req_api_072 to fr72;
    dependency from r_req_api_072 to fr73;
    dependency from r_req_api_074 to fr72;
    dependency from r_req_api_074 to fr73;
    dependency from r_req_api_075 to fr72;
    dependency from r_req_api_075 to fr73;
    dependency from r_req_api_076 to fr72;
    dependency from r_req_api_076 to fr73;
    dependency from r_req_api_077 to fr71;
    dependency from r_req_api_078 to fr71;
    dependency from r_req_api_096 to fr94;
    dependency from r_req_api_097 to fr94;
    dependency from r_req_api_098 to fr94;
    dependency from r_req_api_099 to fr94;
    dependency from r_req_api_100 to fr94;
    dependency from r_req_api_101 to fr94;
    dependency from r_req_api_102 to fr95;
    dependency from r_req_api_103 to fr95;
    dependency from r_req_api_104 to fr95;
    dependency from r_req_cha_001 to r_req_be_001;
    dependency from r_req_cha_002 to r_req_be_002;
    dependency from r_req_cha_003 to r_req_be_003;
    dependency from r_req_cha_004 to r_req_be_004;
    dependency from r_req_cha_005 to r_req_be_005;
    dependency from r_req_cha_006 to r_req_be_006;
    dependency from r_req_cha_007 to r_req_be_018;
    dependency from r_req_cha_008 to r_req_be_021;
    dependency from r_req_cha_009 to r_req_be_022;
    dependency from r_req_cha_010 to r_req_be_023;
    dependency from r_req_cha_011 to r_req_be_024;
    dependency from r_req_cha_012 to r_req_be_025;
    dependency from r_req_cha_013 to r_req_be_026;
    dependency from r_req_cha_014 to r_req_be_027;
    dependency from r_req_cha_015 to r_req_be_028;
    dependency from r_req_cha_016 to r_req_be_029;
    dependency from r_req_cha_017 to r_req_be_030;
    dependency from r_req_cha_018 to r_req_be_031;
    dependency from r_req_cha_019 to r_req_be_032;
    dependency from r_req_cha_020 to r_req_be_074;
    dependency from r_req_cha_030 to r_req_be_006;
    dependency from r_req_cha_031 to r_req_be_006;
    dependency from r_req_cha_032 to r_req_be_006;
    dependency from r_req_cha_033 to r_req_be_006;
    dependency from r_req_cha_034 to r_req_be_006;
    dependency from r_req_cha_035 to r_req_be_006;
    dependency from r_req_cha_036 to r_req_be_006;
    dependency from r_req_cha_040 to r_req_be_078;
    dependency from r_req_cha_041 to r_req_be_078;
    dependency from r_req_cha_042 to r_req_be_078;
    dependency from r_req_cha_043 to r_req_be_078;
    dependency from r_req_cha_044 to r_req_be_078;
    dependency from r_req_cha_045 to r_req_be_078;
    dependency from r_req_cha_046 to r_req_be_078;
    dependency from r_req_cha_047 to r_req_be_078;
    dependency from r_req_cha_048 to r_req_be_078;
    dependency from r_req_cha_049 to r_req_be_078;
    dependency from r_req_cha_050 to r_req_be_078;
    dependency from r_req_cha_051 to r_req_be_078;
    dependency from r_req_cha_052 to r_req_be_078;
    dependency from r_req_cha_053 to r_req_be_078;
    dependency from r_req_cha_054 to r_req_be_078;
    dependency from r_req_cha_055 to r_req_be_078;
    dependency from r_req_cha_056 to r_req_be_078;
    dependency from r_req_cha_057 to r_req_be_078;
    dependency from r_req_cha_058 to r_req_be_078;
    dependency from r_req_cha_059 to r_req_be_078;
    dependency from r_req_cha_060 to r_req_be_078;
    dependency from r_req_cha_061 to r_req_be_078;
    dependency from r_req_cha_062 to r_req_be_078;
    dependency from r_req_cha_063 to r_req_be_078;
    dependency from r_req_cha_064 to r_req_be_078;
    dependency from r_req_cha_065 to r_req_be_078;
    dependency from r_req_cha_066 to r_req_be_078;
    dependency from r_req_cha_067 to r_req_be_078;
    dependency from r_req_cha_068 to r_req_be_078;
    dependency from r_req_cha_069 to r_req_be_078;
    dependency from r_req_cha_070 to r_req_be_078;
    dependency from r_req_cha_071 to r_req_be_078;
    dependency from r_req_cha_072 to r_req_be_078;
    dependency from r_req_cha_073 to r_req_be_078;
    dependency from r_req_cha_074 to r_req_be_078;
    dependency from r_req_cha_075 to r_req_be_078;
    dependency from r_req_wfm_001 to r_req_be_033;
    dependency from r_req_wfm_002 to r_req_be_035;
    dependency from r_req_wfm_003 to r_req_be_036;
    dependency from r_req_wfm_004 to r_req_be_037;
    dependency from r_req_wfm_005 to r_req_be_038;
    dependency from r_req_wfm_006 to r_req_be_039;
    dependency from r_req_wfm_007 to r_req_be_040;
    dependency from r_req_wfm_008 to r_req_be_041;
    dependency from r_req_wfm_009 to r_req_be_042;
    dependency from r_req_wfm_010 to r_req_be_043;
    dependency from r_req_wfm_011 to r_req_be_046;
    dependency from r_req_wfm_012 to r_req_be_047;
    dependency from r_req_wfm_013 to r_req_be_048;
    dependency from r_req_wfm_014 to r_req_be_049;
    dependency from r_req_wfm_015 to r_req_be_050;
    dependency from r_req_wfm_016 to r_req_be_051;
    dependency from r_req_wfm_017 to r_req_be_052;
    dependency from r_req_wfm_018 to r_req_be_053;
    dependency from r_req_wfm_019 to r_req_be_054;
    dependency from r_req_wfm_020 to r_req_be_055;
    dependency from r_req_wfm_021 to r_req_be_056;
    dependency from r_req_wfm_022 to r_req_be_057;
    dependency from r_req_wfm_023 to r_req_be_066;
    dependency from r_req_wfm_024 to r_req_be_067;
    dependency from r_req_wfm_025 to r_req_be_074;
    dependency from r_req_wfm_026 to r_req_be_076;
    dependency from r_req_wfm_027 to r_req_be_053;
    dependency from r_req_wfm_028 to r_req_be_053;
    dependency from r_req_wfm_029 to r_req_be_033;
    dependency from r_req_wfm_030 to r_req_be_033;
    dependency from r_req_wfm_031 to r_req_be_033;
    dependency from r_req_wfm_032 to r_req_be_054;
    dependency from r_req_wfm_033 to r_req_be_033;
    dependency from r_req_wfm_034 to r_req_be_054;
    dependency from r_req_wfm_035 to r_req_be_054;
    dependency from r_req_wfm_036 to r_req_be_033;
    dependency from r_req_wfm_037 to r_req_be_033;
    dependency from r_req_wfm_038 to r_req_be_053;
    dependency from r_req_wfm_039 to r_req_be_033;
    dependency from r_req_wfm_040 to fr36;
    dependency from r_req_wfm_041 to fr36;
    dependency from r_req_wfm_042 to fr36;
    dependency from r_req_wfm_043 to fr37;
    dependency from r_req_wfm_044 to fr37;
    dependency from r_req_wfm_045 to fr37;
    dependency from r_req_wfm_046 to fr37;
    dependency from r_req_wfm_047 to fr37;
    dependency from r_req_wfm_048 to fr37;
    dependency from r_req_wfm_049 to fr37;
    dependency from r_req_wfm_050 to fr38;
    dependency from r_req_wfm_051 to fr38;
    dependency from r_req_wfm_052 to fr38;
    dependency from r_req_wfm_053 to fr38;
    dependency from r_req_wfm_054 to fr38;
    dependency from r_req_wfm_055 to fr38;
    dependency from r_req_wfm_056 to fr38;
    dependency from r_req_wfm_090 to fr38;
    dependency from r_req_wfm_091 to fr38;
    dependency from r_req_wfm_092 to fr38;
    dependency from r_req_wfm_093 to fr38;
    dependency from r_req_wfm_094 to fr38;
    dependency from r_req_wfm_095 to fr38;
    dependency from r_req_wfm_057 to fr45;
    dependency from r_req_wfm_058 to fr45;
    dependency from r_req_wfm_059 to fr45;
    dependency from r_req_wfm_060 to fr45;
    dependency from r_req_wfm_061 to fr47;
    dependency from r_req_wfm_062 to fr47;
    dependency from r_req_wfm_063 to fr47;
    dependency from r_req_wfm_064 to fr47;
    dependency from r_req_wfm_065 to fr47;
    dependency from r_req_wfm_066 to fr47;
    dependency from r_req_wfm_067 to fr38;
    dependency from r_req_wfm_068 to fr45;
    dependency from r_req_wfm_069 to fr45;
    dependency from r_req_wfm_070 to fr45;
    dependency from r_req_wfm_110 to fr45;
    dependency from r_req_wfm_111 to fr45;
    dependency from r_req_wfm_112 to fr45;
    dependency from r_req_wfm_113 to fr45;
    dependency from r_req_wfm_114 to fr45;
    dependency from r_req_wfm_115 to fr45;
    dependency from r_req_wfm_130 to r_req_be_033;
    dependency from r_req_wfm_131 to r_req_be_033;
    dependency from r_req_wfm_132 to r_req_be_033;
    dependency from r_req_wfm_133 to r_req_be_033;
    dependency from r_req_wfm_134 to r_req_be_033;
    dependency from r_req_wfm_135 to r_req_be_033;
    dependency from r_req_wfm_136 to r_req_be_033;
    dependency from r_req_wfm_137 to r_req_be_033;
    dependency from r_req_wfm_138 to r_req_be_033;
    dependency from r_req_wfm_139 to r_req_be_033;
    dependency from r_req_wfm_140 to r_req_be_033;
    dependency from r_req_wfm_141 to r_req_be_033;
    dependency from r_req_wfm_142 to r_req_be_053;
    dependency from r_req_wfm_144 to fr60;
    dependency from r_req_wfm_145 to fr60;
    dependency from r_req_wfm_146 to nfr16;
    dependency from r_req_wfm_147 to nfr16;
    dependency from r_req_wfm_148 to fr57;
    dependency from r_req_wfm_149 to fr57;
    dependency from r_req_wfm_150 to nfr16;
    dependency from r_req_wfm_151 to nfr16;
    dependency from r_req_wfm_152 to fr57;
    dependency from r_req_wfm_153 to fr57;
    dependency from r_req_wfm_154 to fr57;
    dependency from r_req_wfm_155 to fr57;
    dependency from r_req_wfm_156 to fr57;
    dependency from r_req_wfm_157 to fr57;
    dependency from r_req_wfm_158 to fr57;
    dependency from r_req_wfm_159 to fr57;
    dependency from r_req_wfm_160 to fr60;
    dependency from r_req_wfm_161 to fr57;
    dependency from r_req_wfm_162 to fr63;
    dependency from r_req_wfm_163 to fr63;
    dependency from r_req_wfm_164 to fr63;
    dependency from r_req_wfm_165 to fr57;
    dependency from r_req_wfm_166 to fr65;
    dependency from r_req_wfm_167 to fr65;
    dependency from r_req_wfm_168 to nfr17;
    dependency from r_req_wfm_172 to fr72;
    dependency from r_req_wfm_172 to fr73;
    dependency from r_req_wfm_222 to fr47;
    dependency from r_req_wfm_223 to fr47;
    dependency from r_req_wfm_224 to fr47;
    dependency from r_req_wfm_225 to fr47;
    dependency from r_req_wfm_232 to fr47;
    dependency from r_req_run_001 to r_req_wfx_002;
    dependency from r_req_run_002 to r_req_wfx_003;
    dependency from r_req_run_003 to r_req_wfx_004;
    dependency from r_req_run_004 to r_req_wfx_011;
    dependency from r_req_run_005 to r_req_wfx_012;
    dependency from r_req_run_006 to r_req_wfx_013;
    dependency from r_req_run_007 to r_req_wfx_018;
    dependency from r_req_run_008 to r_req_wfx_019;
    dependency from r_req_run_009 to r_req_wfx_020;
    dependency from r_req_run_010 to r_req_wfx_021;
    dependency from r_req_run_011 to r_req_wfx_023;
    dependency from r_req_run_012 to r_req_wfx_019;
    dependency from r_req_run_013 to r_req_wfx_023;
    dependency from r_req_run_014 to if202;
    dependency from r_req_run_015 to r_req_wfx_024;
    dependency from r_req_run_017 to fr38;
    dependency from r_req_run_018 to fr37;
    dependency from r_req_run_019 to fr37;
    dependency from r_req_run_030 to fr37;
    dependency from r_req_run_031 to fr37;
    dependency from r_req_run_032 to fr37;
    dependency from r_req_run_033 to fr37;
    dependency from r_req_run_034 to fr37;
    dependency from r_req_run_035 to fr37;
    dependency from r_req_run_036 to fr64;
    dependency from r_req_run_037 to fr64;
    dependency from r_req_run_038 to fr64;
    dependency from r_req_run_039 to fr64;
    dependency from r_req_run_040 to fr65;
    dependency from r_req_run_041 to fr65;
    dependency from r_req_run_047 to fr65;
    dependency from r_req_run_042 to fr65;
    dependency from r_req_run_043 to fr65;
    dependency from r_req_run_044 to fr65;
    dependency from r_req_run_045 to fr65;
    dependency from r_req_run_046 to fr65;
    dependency from r_req_run_048 to fr65;
    dependency from r_req_run_050 to r_req_wfx_003;
    dependency from r_req_run_051 to r_req_run_002;
    dependency from r_req_run_052 to r_req_run_002;
    dependency from r_req_run_053 to r_req_run_002;
    dependency from r_req_run_054 to r_req_run_002;
    dependency from r_req_tls_001 to r_req_wfx_005;
    dependency from r_req_tls_002 to r_req_wfx_006;
    dependency from r_req_tls_003 to r_req_wfx_007;
    dependency from r_req_tls_004 to r_req_wfx_014;
    dependency from r_req_tls_005 to r_req_wfx_015;
    dependency from r_req_tls_006 to r_req_wfx_016;
    dependency from r_req_tls_007 to r_req_wfx_017;
    dependency from r_req_tls_008 to r_req_wfx_014;
    dependency from r_req_tls_008 to r_req_wfx_019;
    dependency from r_req_log_001 to r_req_wfx_001;
    dependency from r_req_log_002 to r_req_wfx_008;
    dependency from r_req_log_003 to r_req_wfx_009;
    dependency from r_req_log_004 to r_req_wfx_010;
    dependency from r_req_log_005 to r_req_wfx_022;
    dependency from r_req_wfx_001 to r_req_be_020;
    dependency from r_req_wfx_002 to r_req_be_034;
    dependency from r_req_wfx_003 to r_req_be_044;
    dependency from r_req_wfx_004 to r_req_be_045;
    dependency from r_req_wfx_005 to r_req_be_046;
    dependency from r_req_wfx_006 to r_req_be_051;
    dependency from r_req_wfx_007 to r_req_be_056;
    dependency from r_req_wfx_008 to r_req_be_058;
    dependency from r_req_wfx_009 to r_req_be_059;
    dependency from r_req_wfx_010 to r_req_be_060;
    dependency from r_req_wfx_011 to r_req_be_061;
    dependency from r_req_wfx_012 to r_req_be_062;
    dependency from r_req_wfx_013 to r_req_be_063;
    dependency from r_req_wfx_014 to r_req_be_064;
    dependency from r_req_wfx_015 to r_req_be_065;
    dependency from r_req_wfx_016 to r_req_be_067;
    dependency from r_req_wfx_017 to r_req_be_068;
    dependency from r_req_wfx_018 to r_req_be_069;
    dependency from r_req_wfx_019 to r_req_be_070;
    dependency from r_req_wfx_020 to r_req_be_071;
    dependency from r_req_wfx_021 to r_req_be_072;
    dependency from r_req_wfx_022 to r_req_be_074;
    dependency from r_req_wfx_023 to if103;
    dependency from r_req_wfx_024 to if105;
    dependency from r_req_voi_001 to r_req_be_016;
    dependency from r_req_voi_002 to r_req_be_017;
    dependency from r_req_voi_003 to r_req_be_018;
    dependency from r_req_voi_004 to r_req_be_019;
    dependency from r_req_be_001 to fr1;
    dependency from r_req_be_002 to fr1;
    dependency from r_req_be_002 to con6;
    dependency from r_req_be_003 to fr1;
    dependency from r_req_be_003 to nfr7;
    dependency from r_req_be_004 to fr1;
    dependency from r_req_be_005 to fr1;
    dependency from r_req_be_006 to fr1;
    dependency from r_req_be_007 to fr1;
    dependency from r_req_be_007 to fr5;
    dependency from r_req_be_007 to nfr8;
    dependency from r_req_be_008 to fr21;
    dependency from r_req_be_009 to fr21;
    dependency from r_req_be_010 to fr21;
    dependency from r_req_be_011 to fr21;
    dependency from r_req_be_012 to nfr6;
    dependency from r_req_be_013 to con4;
    dependency from r_req_be_013 to nfr6;
    dependency from r_req_be_014 to fr21;
    dependency from r_req_be_014 to fr5;
    dependency from r_req_be_014 to fr16;
    dependency from r_req_be_015 to con6;
    dependency from r_req_be_015 to fr5;
    dependency from r_req_be_016 to fr3;
    dependency from r_req_be_017 to fr3;
    dependency from r_req_be_018 to fr31;
    dependency from r_req_be_019 to fr31;
    dependency from r_req_be_020 to fr4;
    dependency from r_req_be_021 to fr25;
    dependency from r_req_be_022 to fr23;
    dependency from r_req_be_023 to fr23;
    dependency from r_req_be_023 to fr27;
    dependency from r_req_be_024 to fr14;
    dependency from r_req_be_025 to fr14;
    dependency from r_req_be_025 to nfr3;
    dependency from r_req_be_026 to fr14;
    dependency from r_req_be_027 to fr15;
    dependency from r_req_be_028 to fr27;
    dependency from r_req_be_029 to fr27;
    dependency from r_req_be_029 to fr29;
    dependency from r_req_be_030 to fr29;
    dependency from r_req_be_031 to fr29;
    dependency from r_req_be_031 to con6;
    dependency from r_req_be_032 to fr28;
    dependency from r_req_be_033 to fr6;
    dependency from r_req_be_034 to fr6;
    dependency from r_req_be_035 to fr7;
    dependency from r_req_be_036 to fr7;
    dependency from r_req_be_037 to fr7;
    dependency from r_req_be_038 to fr7;
    dependency from r_req_be_038 to fr20;
    dependency from r_req_be_039 to fr26;
    dependency from r_req_be_039 to fr20;
    dependency from r_req_be_040 to fr20;
    dependency from r_req_be_041 to fr30;
    dependency from r_req_be_042 to fr33;
    dependency from r_req_be_043 to fr32;
    dependency from r_req_be_044 to fr8;
    dependency from r_req_be_045 to fr8;
    dependency from r_req_be_046 to fr9;
    dependency from r_req_be_047 to fr9;
    dependency from r_req_be_048 to fr9;
    dependency from r_req_be_049 to fr9;
    dependency from r_req_be_050 to fr9;
    dependency from r_req_be_050 to fr10;
    dependency from r_req_be_051 to fr10;
    dependency from r_req_be_052 to fr10;
    dependency from r_req_be_053 to fr11;
    dependency from r_req_be_054 to fr11;
    dependency from r_req_be_055 to fr11;
    dependency from r_req_be_056 to fr12;
    dependency from r_req_be_057 to fr13;
    dependency from r_req_be_058 to fr16;
    dependency from r_req_be_059 to fr16;
    dependency from r_req_be_060 to fr16;
    dependency from r_req_be_061 to fr18;
    dependency from r_req_be_062 to nfr2;
    dependency from r_req_be_063 to nfr2;
    dependency from r_req_be_064 to nfr3;
    dependency from r_req_be_065 to nfr3;
    dependency from r_req_be_066 to nfr4;
    dependency from r_req_be_067 to nfr4;
    dependency from r_req_be_068 to nfr5;
    dependency from r_req_be_069 to nfr7;
    dependency from r_req_be_070 to nfr7;
    dependency from r_req_be_071 to nfr7;
    dependency from r_req_be_072 to con2;
    dependency from r_req_be_072 to nfr7;
    dependency from r_req_be_073 to con3;
    dependency from r_req_be_073 to nfr9;
    dependency from r_req_be_074 to nfr8;
    dependency from r_req_be_074 to con7;
    dependency from r_req_be_075 to nfr9;
    dependency from r_req_be_076 to fr22;
    dependency from r_req_be_076 to fr30;
    dependency from r_req_be_076 to fr7;
    dependency from r_req_be_078 to fr35;
    dependency from r_req_be_077 to fr21;
    dependency from r_req_sly_001 to r_req_db_001;
    dependency from r_req_sly_002 to r_req_db_002;
    dependency from r_req_sly_003 to r_req_db_003;
    dependency from r_req_sly_004 to r_req_db_004;
    dependency from r_req_sly_005 to r_req_db_005;
    dependency from r_req_sly_006 to r_req_db_006;
    dependency from r_req_sly_007 to r_req_db_007;
    dependency from r_req_sly_008 to r_req_db_008;
    dependency from r_req_sly_009 to r_req_db_009;
    dependency from r_req_sly_010 to r_req_db_016;
    dependency from r_req_sly_011 to r_req_db_017;
    dependency from r_req_sly_012 to if102;
    dependency from r_req_sly_013 to r_req_sly_004;
    dependency from r_req_sly_014 to r_req_sly_004;
    dependency from r_req_sly_015 to r_req_sly_004;
    dependency from r_req_sly_023 to nfr16;
    dependency from r_req_sly_029 to nfr16;
    dependency from r_req_sly_036 to nfr16;
    dependency from r_req_sly_038 to nfr16;
    dependency from r_req_gtb_001 to r_req_db_002;
    dependency from r_req_gtb_002 to r_req_db_004;
    dependency from r_req_gtb_003 to r_req_db_011;
    dependency from r_req_gtb_004 to r_req_db_018;
    dependency from r_req_gtb_005 to fr40;
    dependency from r_req_gtb_006 to fr40;
    dependency from r_req_gtb_007 to fr40;
    dependency from r_req_gtb_008 to fr40;
    dependency from r_req_gtb_009 to fr40;
    dependency from r_req_gtb_010 to fr40;
    dependency from r_req_gtb_011 to fr40;
    dependency from r_req_gtb_012 to fr40;
    dependency from r_req_gtb_013 to fr40;
    dependency from r_req_gtb_014 to fr40;
    dependency from r_req_gtb_015 to fr40;
    dependency from r_req_gtb_016 to fr40;
    dependency from r_req_gtb_017 to fr40;
    dependency from r_req_gtb_018 to fr40;
    dependency from r_req_gtb_019 to fr40;
    dependency from r_req_gtb_020 to fr40;
    dependency from r_req_gtb_021 to fr40;
    dependency from r_req_gtb_022 to fr40;
    dependency from r_req_gtb_023 to fr40;
    dependency from r_req_gtb_024 to fr40;
    dependency from r_req_gtb_025 to fr40;
    dependency from r_req_gtb_026 to fr40;
    dependency from r_req_gtb_027 to fr40;
    dependency from r_req_gtb_028 to fr40;
    dependency from r_req_gtb_029 to fr60;
    dependency from r_req_gtb_030 to fr60;
    dependency from r_req_gtb_031 to fr60;
    dependency from r_req_gtb_032 to fr57;
    dependency from r_req_gtb_033 to fr63;
    dependency from r_req_gtb_034 to fr63;
    dependency from r_req_gtb_035 to fr64;
    dependency from r_req_gtb_036 to fr63;
    dependency from r_req_gtb_037 to fr63;
    dependency from r_req_gtb_038 to fr63;
    dependency from r_req_gtb_039 to fr63;
    dependency from r_req_gtb_040 to fr63;
    dependency from r_req_gtb_041 to fr63;
    dependency from r_req_gtb_042 to fr63;
    dependency from r_req_gtb_043 to fr63;
    dependency from r_req_gtb_044 to fr63;
    dependency from r_req_gtb_045 to fr63;
    dependency from r_req_gtb_046 to fr63;
    dependency from r_req_gtb_047 to fr63;
    dependency from r_req_gtb_048 to fr63;
    dependency from r_req_gtb_049 to fr64;
    dependency from r_req_gtb_050 to fr64;
    dependency from r_req_gtb_051 to fr64;
    dependency from r_req_gtb_052 to fr63;
    dependency from r_req_gtb_053 to fr65;
    dependency from r_req_gtb_054 to fr65;
    dependency from r_req_gtb_055 to fr65;
    dependency from r_req_gtb_056 to fr65;
    dependency from r_req_gtb_057 to fr65;
    dependency from r_req_gtb_058 to fr65;
    dependency from r_req_gtb_059 to fr65;
    dependency from r_req_gtb_060 to nfr17;
    dependency from r_req_rtb_001 to r_req_db_002;
    dependency from r_req_rtb_002 to r_req_db_010;
    dependency from r_req_rtb_003 to r_req_db_012;
    dependency from r_req_rtb_004 to r_req_db_013;
    dependency from r_req_rtb_005 to r_req_db_014;
    dependency from r_req_rtb_006 to r_req_db_015;
    dependency from r_req_rtb_007 to r_req_db_002;
    dependency from r_req_rtb_008 to r_req_db_002;
    dependency from r_req_rtb_009 to r_req_db_002;
    dependency from r_req_rtb_010 to fr52;
    dependency from r_req_rtb_011 to fr80;
    dependency from r_req_db_001 to nfr8;
    dependency from r_req_db_001 to con7;
    dependency from r_req_db_001 to nfr9;
    dependency from r_req_db_002 to nfr8;
    dependency from r_req_db_003 to fr7;
    dependency from r_req_db_003 to fr22;
    dependency from r_req_db_004 to fr22;
    dependency from r_req_db_004 to fr7;
    dependency from r_req_db_005 to fr21;
    dependency from r_req_db_006 to nfr8;
    dependency from r_req_db_006 to fr5;
    dependency from r_req_db_007 to nfr8;
    dependency from r_req_db_008 to fr19;
    dependency from r_req_db_008 to nfr8;
    dependency from r_req_db_009 to fr22;
    dependency from r_req_db_010 to fr26;
    dependency from r_req_db_011 to fr30;
    dependency from r_req_db_012 to fr27;
    dependency from r_req_db_013 to fr14;
    dependency from r_req_db_014 to fr28;
    dependency from r_req_db_015 to fr12;
    dependency from r_req_db_016 to nfr5;
    dependency from r_req_db_016 to nfr6;
    dependency from r_req_db_017 to nfr9;
    dependency from r_req_db_018 to fr20;
    dependency from r_req_db_018 to fr26;
    dependency from r_req_evl_001 to r_req_ops_001;
    dependency from r_req_evl_002 to r_req_ops_002;
    dependency from r_req_evl_003 to r_req_ops_003;
    dependency from r_req_evl_004 to r_req_ops_004;
    dependency from r_req_evl_005 to r_req_ops_005;
    dependency from r_req_evl_006 to r_req_ops_006;
    dependency from r_req_evl_007 to r_req_ops_017;
    dependency from r_req_evl_008 to r_req_ops_018;
    dependency from r_req_evl_009 to r_req_ops_019;
    dependency from r_req_evl_010 to r_req_ops_020;
    dependency from r_req_evl_011 to r_req_ops_001;
    dependency from r_req_evl_011 to r_req_ops_004;
    dependency from r_req_evl_012 to r_req_cha_073;
    dependency from r_req_evl_012 to r_req_ops_001;
    dependency from r_req_evl_013 to r_req_evl_004;
    dependency from r_req_evl_013 to r_req_ops_001;
    dependency from r_req_evl_014 to r_req_evl_001;
    dependency from r_req_evl_015 to r_req_evl_014;
    dependency from r_req_opr_001 to r_req_ops_007;
    dependency from r_req_opr_002 to r_req_ops_008;
    dependency from r_req_opr_003 to r_req_ops_009;
    dependency from r_req_opr_004 to r_req_ops_010;
    dependency from r_req_opr_005 to r_req_ops_011;
    dependency from r_req_opr_006 to r_req_ops_012;
    dependency from r_req_opr_007 to r_req_ops_013;
    dependency from r_req_opr_008 to r_req_ops_014;
    dependency from r_req_opr_009 to r_req_ops_015;
    dependency from r_req_opr_010 to r_req_ops_016;
    dependency from r_req_opr_011 to fr48;
    dependency from r_req_opr_013 to fr95;
    dependency from r_req_ops_001 to fr17;
    dependency from r_req_ops_002 to fr17;
    dependency from r_req_ops_003 to fr17;
    dependency from r_req_ops_004 to fr26;
    dependency from r_req_ops_005 to fr26;
    dependency from r_req_ops_005 to fr20;
    dependency from r_req_ops_006 to fr20;
    dependency from r_req_ops_007 to fr19;
    dependency from r_req_ops_008 to fr19;
    dependency from r_req_ops_008 to fr21;
    dependency from r_req_ops_009 to fr19;
    dependency from r_req_ops_010 to fr19;
    dependency from r_req_ops_011 to fr19;
    dependency from r_req_ops_012 to fr19;
    dependency from r_req_ops_013 to nfr9;
    dependency from r_req_ops_014 to nfr6;
    dependency from r_req_ops_014 to con5;
    dependency from r_req_ops_015 to con1;
    dependency from r_req_ops_015 to nfr5;
    dependency from r_req_ops_016 to con2;
    dependency from r_req_ops_016 to nfr7;
    dependency from r_req_ops_017 to nfr7;
    dependency from r_req_ops_018 to nfr2;
    dependency from r_req_ops_018 to fr17;
    dependency from r_req_ops_019 to fr9;
    dependency from r_req_ops_019 to fr10;
    dependency from r_req_ops_019 to fr11;
    dependency from r_req_ops_019 to fr26;
    dependency from r_req_ops_020 to fr20;
    dependency from r_req_ops_020 to nfr2;
    dependency from r_req_ops_020 to nfr4;
    dependency from r_req_ga_001 to fr22;
    dependency from r_req_ga_002 to fr22;
    dependency from r_req_ga_003 to fr22;
    dependency from r_req_ga_003 to fr7;
    dependency from r_req_ga_004 to fr22;
    dependency from r_req_ga_005 to fr22;
    dependency from r_req_ga_005 to con7;
    dependency from r_req_ga_006 to fr30;
    dependency from r_req_ga_007 to fr21;
    dependency from r_req_ga_007 to nfr6;
    dependency from r_req_ga_008 to fr22;
    dependency from r_req_ga_009 to con3;
    dependency from r_req_ga_009 to fr22;
    dependency from r_req_ga_010 to nfr5;
    dependency from r_req_ga_011 to nfr9;
    dependency from r_req_ga_012 to fr51;
    dependency from r_req_ga_013 to fr51;
    dependency from r_req_ga_014 to nfr14;
    dependency from r_req_ga_015 to nfr14;
    dependency from r_req_ga_016 to nfr14;
    dependency from r_req_ga_017 to fr55;
    dependency from r_req_ga_017 to nfr14;
    dependency from r_req_ga_018 to fr48;
    dependency from r_req_ga_019 to fr48;
    dependency from r_req_ga_020 to fr48;
    dependency from r_req_ga_021 to fr48;
    dependency from r_req_ga_022 to nfr12;
    dependency from r_req_ga_023 to fr48;
    dependency from r_req_ga_045 to fr48;
    dependency from r_req_ga_024 to fr49;
    dependency from r_req_ga_025 to fr49;
    dependency from r_req_ga_026 to fr50;
    dependency from r_req_ga_027 to fr50;
    dependency from r_req_ga_028 to fr50;
    dependency from r_req_ga_029 to fr54;
    dependency from r_req_ga_030 to fr52;
    dependency from r_req_ga_031 to fr52;
    dependency from r_req_ga_032 to fr52;
    dependency from r_req_ga_033 to fr52;
    dependency from r_req_ga_034 to fr53;
    dependency from r_req_ga_035 to fr53;
    dependency from r_req_ga_036 to fr51;
    dependency from r_req_ga_044 to fr51;
    dependency from r_req_ga_037 to fr50;
    dependency from r_req_ga_038 to fr55;
    dependency from r_req_ga_039 to fr55;
    dependency from r_req_ga_040 to fr55;
    dependency from r_req_ga_041 to nfr14;
    dependency from r_req_ga_042 to nfr13;
    dependency from r_req_ga_043 to r_req_ga_005;
    dependency from r_req_ga_043 to fr49;
    dependency from r_req_ga_043 to fr48;
    dependency from r_req_ga_043 to nfr14;
    dependency from r_req_ga_061 to fr70;
    dependency from r_req_ga_062 to fr70;
    dependency from r_req_ga_090 to fr70;
    dependency from r_req_ga_064 to r_req_ga_032;
    dependency from r_req_ga_065 to fr71;
    dependency from r_req_ga_065 to fr72;
    dependency from r_req_ga_066 to fr72;
    dependency from r_req_ga_067 to fr70;
    dependency from r_req_ga_070 to fr73;
    dependency from r_req_ga_071 to fr73;
    dependency from r_req_ga_078 to fr72;
    dependency from r_req_ga_078 to fr73;
    dependency from r_req_ga_082 to fr70;
    dependency from r_req_ga_083 to nfr14;
    dependency from r_req_ga_084 to nfr14;
    dependency from r_req_ga_085 to nfr14;
    dependency from r_req_ga_086 to nfr19;
    dependency from r_req_ga_087 to nfr19;
    dependency from r_req_ga_088 to fr70;
    dependency from r_req_ga_088 to fr71;
    dependency from r_req_ga_088 to fr72;
    dependency from r_req_ga_088 to fr73;
    dependency from r_req_ga_089 to fr70;
    dependency from r_req_ga_089 to fr71;
    dependency from r_req_ga_089 to fr72;
    dependency from r_req_ga_089 to fr73;
    dependency from r_req_ga_140 to fr74;
    dependency from r_req_ga_141 to fr74;
    dependency from r_req_ga_142 to fr74;
    dependency from r_req_ga_143 to fr74;
    dependency from r_req_ga_144 to fr74;
    dependency from r_req_ga_145 to fr74;
    dependency from r_req_ga_146 to fr94;
    dependency from r_req_ga_147 to fr94;
    dependency from r_req_ga_148 to fr94;
    dependency from r_req_ga_149 to fr94;
    dependency from r_req_ga_150 to fr94;
    dependency from r_req_ga_151 to fr94;
    dependency from r_req_ga_151 to fr48;
    dependency from r_req_ga_152 to fr94;
    dependency from r_req_ga_153 to fr95;
    dependency from r_req_ga_154 to fr95;
    dependency from r_req_ga_155 to fr95;
    dependency from r_req_ga_156 to fr95;
    dependency from r_req_ga_159 to fr95;
    dependency from r_req_ga_157 to fr95;
    dependency from r_req_ga_158 to fr50;
    dependency from r_req_cgb_033 to fr41;
    dependency from r_req_cgb_034 to fr41;
    dependency from r_req_api_090 to if106;
    dependency from r_req_api_091 to if106;
    dependency from r_req_api_092 to if106;
    dependency from r_req_api_093 to if106;
    dependency from r_req_api_094 to if106;
    dependency from r_req_api_095 to if106;
    dependency from r_req_ga_091 to fr76;
    dependency from r_req_ga_091 to fr77;
    dependency from r_req_ga_092 to fr76;
    dependency from r_req_ga_092 to fr77;
    dependency from r_req_ga_093 to fr76;
    dependency from r_req_ga_093 to fr77;
    dependency from r_req_ga_094 to fr76;
    dependency from r_req_ga_094 to fr77;
    dependency from r_req_ga_095 to fr76;
    dependency from r_req_ga_095 to fr77;
    dependency from r_req_ga_096 to fr76;
    dependency from r_req_ga_096 to fr77;
    dependency from r_req_ga_097 to fr78;
    dependency from r_req_ga_097 to nfr20;
    dependency from r_req_ga_098 to fr78;
    dependency from r_req_ga_099 to fr78;
    dependency from r_req_ga_100 to fr78;
    dependency from r_req_ga_101 to fr78;
    dependency from r_req_ga_102 to fr76;
    dependency from r_req_ga_102 to fr78;
    dependency from r_req_ga_102 to fr79;
    dependency from r_req_ga_103 to fr78;
    dependency from r_req_ga_103 to nfr20;
    dependency from r_req_ga_104 to fr78;
    dependency from r_req_ga_104 to nfr20;
    dependency from r_req_ga_105 to fr78;
    dependency from r_req_ga_105 to nfr20;
    dependency from r_req_ga_106 to fr78;
    dependency from r_req_ga_106 to nfr20;
    dependency from r_req_ga_107 to fr78;
    dependency from r_req_ga_107 to nfr20;
    dependency from r_req_ga_108 to fr78;
    dependency from r_req_ga_109 to fr78;
    dependency from r_req_ga_109 to nfr20;
    dependency from r_req_ga_110 to fr78;
    dependency from r_req_ga_110 to nfr20;
    dependency from r_req_ga_111 to fr78;
    dependency from r_req_ga_111 to nfr20;
    dependency from r_req_ga_112 to fr78;
    dependency from r_req_ga_112 to nfr20;
    dependency from r_req_ga_113 to fr79;
    dependency from r_req_ga_113 to nfr20;
    dependency from r_req_ga_114 to fr79;
    dependency from r_req_ga_114 to nfr20;
    dependency from r_req_ga_115 to fr79;
    dependency from r_req_ga_115 to nfr20;
    dependency from r_req_ga_116 to fr79;
    dependency from r_req_ga_116 to nfr20;
    dependency from r_req_ga_117 to fr79;
    dependency from r_req_ga_117 to nfr20;
    dependency from r_req_ga_118 to fr76;
    dependency from r_req_ga_118 to fr78;
    dependency from r_req_ga_118 to fr79;
    dependency from r_req_ga_119 to fr76;
    dependency from r_req_ga_119 to fr78;
    dependency from r_req_ga_119 to fr79;
    dependency from r_req_ga_120 to fr76;
    dependency from r_req_ga_120 to fr78;
    dependency from r_req_ga_120 to fr79;
    dependency from r_req_ga_121 to fr76;
    dependency from r_req_ga_121 to fr78;
    dependency from r_req_ga_121 to fr79;
    dependency from r_req_ga_122 to fr76;
    dependency from r_req_ga_122 to fr78;
    dependency from r_req_ga_122 to fr79;
    dependency from r_req_ga_124 to fr76;
    dependency from r_req_ga_124 to fr78;
    dependency from r_req_ga_124 to fr79;
    dependency from r_req_ga_124 to nfr14;
    dependency from r_req_ga_125 to fr80;
    dependency from r_req_ga_126 to fr80;
    dependency from r_req_ga_127 to fr80;
    dependency from r_req_ga_128 to fr78;
    dependency from r_req_ga_128 to fr79;
    dependency from r_req_ga_129 to fr78;
    dependency from r_req_ga_129 to fr79;
    dependency from r_req_ga_130 to fr78;
    dependency from r_req_ga_130 to nfr20;
    dependency from r_req_ga_130 to fr76;
    dependency from r_req_ga_131 to fr81;
    dependency from r_req_ga_132 to fr76;
    dependency from r_req_ga_132 to fr77;
    dependency from r_req_ga_132 to fr78;
    dependency from r_req_ga_132 to fr79;
    dependency from r_req_ga_132 to fr80;
    dependency from r_req_ga_133 to fr76;
    dependency from r_req_ga_133 to fr77;
    dependency from r_req_ga_133 to fr78;
    dependency from r_req_ga_133 to fr79;
    dependency from r_req_ga_133 to fr80;
    dependency from r_req_ga_134 to fr76;
    dependency from r_req_ga_134 to fr77;
    dependency from r_req_ga_134 to fr78;
    dependency from r_req_ga_134 to fr79;
    dependency from r_req_ga_134 to fr80;
    dependency from r_req_rcx_001 to fr122;
    dependency from r_req_rcx_002 to fr122;
    dependency from r_req_rcx_003 to fr122;
    dependency from r_req_rcx_004 to fr125;
    dependency from r_req_rcx_005 to fr125;
    dependency from r_req_rcx_006 to fr123;
    dependency from r_req_rcx_006 to fr124;
    dependency from r_req_rcx_006 to nfr035;
    dependency from r_req_rcx_007 to fr123;
    dependency from r_req_rcx_007 to fr124;
    dependency from r_req_rcx_007 to nfr035;
    dependency from r_req_rcx_008 to fr123;
    dependency from r_req_rcx_008 to fr124;
    dependency from r_req_rcx_008 to nfr035;
    dependency from r_req_rcx_009 to fr123;
    dependency from r_req_rcx_009 to fr124;
    dependency from r_req_rcx_009 to nfr035;
    dependency from r_req_rcx_010 to fr123;
    dependency from r_req_rcx_010 to fr124;
    dependency from r_req_rcx_010 to nfr035;
    dependency from r_req_rcx_011 to fr123;
    dependency from r_req_rcx_011 to fr124;
    dependency from r_req_rcx_011 to nfr031;
    dependency from r_req_rcx_012 to fr123;
    dependency from r_req_rcx_012 to fr124;
    dependency from r_req_rcx_012 to nfr031;
    dependency from r_req_rcx_013 to fr125;
    dependency from r_req_rcx_014 to nfr031;
    dependency from r_req_rcx_015 to nfr031;
    dependency from r_req_rcx_016 to nfr031;
    dependency from r_req_rcx_017 to nfr033;
    dependency from r_req_rcx_018 to fr123;
    dependency from r_req_rcx_018 to fr124;
    dependency from r_req_rcx_018 to nfr035;
    dependency from r_req_rcx_019 to fr123;
    dependency from r_req_rcx_019 to fr124;
    dependency from r_req_rcx_019 to nfr035;
    dependency from r_req_rcx_020 to fr123;
    dependency from r_req_rcx_020 to fr124;
    dependency from r_req_rcx_020 to nfr035;
    dependency from r_req_rcx_021 to fr123;
    dependency from r_req_rcx_021 to fr124;
    dependency from r_req_rcx_021 to nfr035;
    dependency from r_req_rcx_022 to fr123;
    dependency from r_req_rcx_022 to fr124;
    dependency from r_req_rcx_022 to nfr035;
    dependency from r_req_rcx_023 to fr123;
    dependency from r_req_rcx_023 to fr124;
    dependency from r_req_rcx_023 to fr127;
    dependency from r_req_rcx_024 to fr126;
    dependency from r_req_rcx_025 to fr126;
    dependency from r_req_rcx_026 to nfr033;
    dependency from r_req_rcx_027 to nfr033;
    dependency from r_req_rcx_028 to nfr032;
    dependency from r_req_rcx_029 to fr127;
    dependency from r_req_rcx_030 to fr122;
    dependency from r_req_rcx_031 to fr122;
    dependency from r_req_rcx_032 to fr123;
    dependency from r_req_rcx_032 to fr124;
    dependency from r_req_rcx_032 to nfr031;
    dependency from r_req_rcx_033 to fr123;
    dependency from r_req_rcx_033 to fr124;
    dependency from r_req_rcx_033 to nfr035;
    dependency from r_req_rcx_034 to fr123;
    dependency from r_req_rcx_034 to fr124;
    dependency from r_req_rcx_034 to nfr035;
}
// END GENERATED: node requirements
