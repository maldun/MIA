/*
 * MIA, the node-shaped architecture (G-V4.KOKORO Plan step 2; D-968, D-969, D-970; adopted 2026-12-13 from the Explore preview
 * goals/G-V4.KOKORO/architecture-preview.sysml, whose explanation architecture-preview.md stays valid).
 *
 * A supplement of specs/mia/architecture.sysml, like MIA_Context.sysml and MIA_Behavior.sysml: standalone, it imports nothing, and the
 * functional model of architecture.sysml (MiaSystem with its subsystems, the requirements and their allocation) is unchanged. How the
 * functional subsystems move into the nodes is decided with the node tree of decomposition.yaml (amendment of KOKORO step 2).
 *
 * Two packages:
 *   MIA_Nodes_Today  today's node tree of specs/mia/decomposition.yaml as the part tree; every interface IF-nnn is a port def, its provider
 *                    holds the port, every consumer the conjugate, one connect per provider-consumer pair in the closest common parent;
 *                    a boundary interface is a port of the inner node, bound to the child that the record names. Places where the CODE
 *                    crosses a node border outside these interfaces are marked HIDDEN (findings.md section 4): the seams of
 *                    G-V4.KOKORO.SEAMS close them (HR-004, HR-006) and the marks go when they are closed.
 *   MIA_Nodes_Cut    the cut of D-756 and D-961 to D-966: KokoroCore (with its optional graph web part, D-963), MiaAgent and MiaWeb;
 *                    dependencies point web -> agent -> core only. The core's new ports have names only; their IF numbers come from
 *                    the register (step 4). The chat agent's model calls go through the core's ModelAccess port, like the runner's
 *                    (owner 2026-12-13, HLS Q-4); the chat itself is unchanged.
 * Open: which skill files and library entries travel with the core (HLS Q-7); the node N-4.2 Operation has no interface of record.
 */

package MIA_Nodes_Today {

    // ------------------------------------------------ items and ports, one port def per interface, seen from the provider

    item def Request;
    item def Answer;

    port def ChatApiPort        { in item request : Request; out item answer : Answer; }   // IF-101 chat, expression, audio and REST API
    port def StoragePort        { in item request : Request; out item answer : Answer; }   // IF-102 storage interface
    port def ModelServerPort    { in item request : Request; out item answer : Answer; }   // IF-103 model server (external provider)
    port def GraphApiPort       { in item request : Request; out item answer : Answer; }   // IF-104 workflow and graph API
    port def EvalAccessPort     { in item request : Request; out item answer : Answer; }   // IF-105 evaluation access
    port def BuildRoutePort     { in item request : Request; out item answer : Answer; }   // IF-106 build route
    port def BuilderResultPort  { out item answer : Answer; }                              // IF-107 record of a builder run
    port def CharacterBridgePort{ in item request : Request; out item answer : Answer; }   // IF-111 character bridge
    port def VoicePlayerPort    { in item request : Request; out item answer : Answer; }   // IF-112 voice player
    port def ChatTurnPort       { in item request : Request; out item answer : Answer; }   // IF-201 chat turn
    port def RunWorkflowPort    { in item request : Request; out item answer : Answer; }   // IF-202 run a workflow
    port def WorkflowLibraryPort{ in item request : Request; out item answer : Answer; }   // IF-203 workflow library
    port def SpeechPort         { in item request : Request; out item answer : Answer; }   // IF-204 speech synthesis
    port def GraphTablesPort    { out item answer : Answer; }                              // IF-301 graph table definitions
    port def RecordTablesPort   { out item answer : Answer; }                              // IF-302 record table definitions
    port def RunEventsPort      { in item request : Request; out item answer : Answer; }   // IF-401 run event log
    port def ToolCallsPort      { in item request : Request; out item answer : Answer; }   // IF-402 tool calls
    port def WebSourcePort      { in item request : Request; out item answer : Answer; }   // IF-404 web search and fetch (external)
    port def ScholarSourcePort  { in item request : Request; out item answer : Answer; }   // IF-405 scholarly sources (external)

    interface def ChatApiLink         { end provider : ChatApiPort;         end consumer : ~ChatApiPort; }
    interface def StorageLink         { end provider : StoragePort;         end consumer : ~StoragePort; }
    interface def GraphApiLink        { end provider : GraphApiPort;        end consumer : ~GraphApiPort; }
    interface def EvalAccessLink      { end provider : EvalAccessPort;      end consumer : ~EvalAccessPort; }
    interface def BuildRouteLink      { end provider : BuildRoutePort;      end consumer : ~BuildRoutePort; }
    interface def BuilderResultLink   { end provider : BuilderResultPort;   end consumer : ~BuilderResultPort; }
    interface def CharacterBridgeLink { end provider : CharacterBridgePort; end consumer : ~CharacterBridgePort; }
    interface def VoicePlayerLink     { end provider : VoicePlayerPort;     end consumer : ~VoicePlayerPort; }
    interface def ChatTurnLink        { end provider : ChatTurnPort;        end consumer : ~ChatTurnPort; }
    interface def RunWorkflowLink     { end provider : RunWorkflowPort;     end consumer : ~RunWorkflowPort; }
    interface def WorkflowLibraryLink { end provider : WorkflowLibraryPort; end consumer : ~WorkflowLibraryPort; }
    interface def SpeechLink          { end provider : SpeechPort;          end consumer : ~SpeechPort; }
    interface def GraphTablesLink     { end provider : GraphTablesPort;     end consumer : ~GraphTablesPort; }
    interface def RecordTablesLink    { end provider : RecordTablesPort;    end consumer : ~RecordTablesPort; }
    interface def RunEventsLink       { end provider : RunEventsPort;       end consumer : ~RunEventsPort; }
    interface def ToolCallsLink       { end provider : ToolCallsPort;       end consumer : ~ToolCallsPort; }

    // ------------------------------------------------ N-1 Web Frontend

    part def N1_1_ChatAndLoginViews {
        port chatApi : ~ChatApiPort;
        port bridge : ~CharacterBridgePort;
        port player : ~VoicePlayerPort;
    }
    part def N1_2_CharacterView { port bridge : CharacterBridgePort; }
    part def N1_3_VoicePlayback { port player : VoicePlayerPort; }
    part def N1_WebFrontend {
        port chatApi : ~ChatApiPort;
        part n1_1 : N1_1_ChatAndLoginViews;
        part n1_2 : N1_2_CharacterView;
        part n1_3 : N1_3_VoicePlayback;
        interface if111 : CharacterBridgeLink connect n1_2.bridge to n1_1.bridge;
        interface if112 : VoicePlayerLink connect n1_3.player to n1_1.player;
        bind chatApi = n1_1.chatApi;
    }

    // ------------------------------------------------ N-2 Backend

    part def N2_1_ApiAndAccounts {
        port chatApi : ChatApiPort;
        port graphApi : GraphApiPort;
        port buildRoute : BuildRoutePort;
        port builderResult : ~BuilderResultPort;
        port storage : ~StoragePort;
        port chatTurn : ~ChatTurnPort;
        port workflowLibrary : ~WorkflowLibraryPort;
        // HIDDEN (findings 2, 14): the graph edit semantics and the builder runs live here (graph_api_v2.py); N-2.3 imports them back
    }
    part def N2_2_ChatAgent {
        port chatTurn : ChatTurnPort;
        port storage : ~StoragePort;
        port runWorkflow : ~RunWorkflowPort;
        port workflowLibrary : ~WorkflowLibraryPort;
        port speech : ~SpeechPort;
        // HIDDEN: Communicator calls the model server directly (communicator.py:217-226); IF-103 is declared for N-2.4 only
    }
    part def N2_3_WorkflowManagement {
        port workflowLibrary : WorkflowLibraryPort;
        port storage : ~StoragePort;
        port runWorkflow : ~RunWorkflowPort;
        // HIDDEN (finding 2): workflow_library.py:246 imports graph_api_v2 of N-2.1
    }
    part def N2_4_1_PipelineRunner {
        port runWorkflow : RunWorkflowPort;
        port evalAccess : EvalAccessPort;
        port workflowLibrary : ~WorkflowLibraryPort;
        port modelServer : ~ModelServerPort;
        port runEvents : ~RunEventsPort;
        port toolCalls : ~ToolCallsPort;
        // HIDDEN (finding 6): core.py:10 imports behaviour (speech rules of N-2.2)
    }
    part def N2_4_2_ToolsAndSandbox {
        port toolCalls : ToolCallsPort;
        port runEvents : ~RunEventsPort;
        port web : ~WebSourcePort;
        port scholar : ~ScholarSourcePort;
    }
    part def N2_4_3_RunLog {
        port runEvents : RunEventsPort;
        port storage : ~StoragePort;
    }
    part def N2_4_WorkflowExecution {
        port runWorkflow : RunWorkflowPort;
        port evalAccess : EvalAccessPort;
        port workflowLibrary : ~WorkflowLibraryPort;
        port modelServer : ~ModelServerPort;
        port storage : ~StoragePort;
        port web : ~WebSourcePort;          // GAP: IF-404 is consumed by N-2.4.2 but missing from the boundary lists of N-2 and N-2.4
        port scholar : ~ScholarSourcePort;  // GAP: the same for IF-405
        part n2_4_1 : N2_4_1_PipelineRunner;
        part n2_4_2 : N2_4_2_ToolsAndSandbox;
        part n2_4_3 : N2_4_3_RunLog;
        interface if401a : RunEventsLink connect n2_4_3.runEvents to n2_4_1.runEvents;
        interface if401b : RunEventsLink connect n2_4_3.runEvents to n2_4_2.runEvents;
        interface if402 : ToolCallsLink connect n2_4_2.toolCalls to n2_4_1.toolCalls;
        bind runWorkflow = n2_4_1.runWorkflow;
        bind evalAccess = n2_4_1.evalAccess;
        bind workflowLibrary = n2_4_1.workflowLibrary;
        bind modelServer = n2_4_1.modelServer;
        bind storage = n2_4_3.storage;
        bind web = n2_4_2.web;
        bind scholar = n2_4_2.scholar;
    }
    part def N2_5_VoiceSynthesis { port speech : SpeechPort; }
    part def N2_Backend {
        port chatApi : ChatApiPort;
        port graphApi : GraphApiPort;
        port buildRoute : BuildRoutePort;
        port builderResult : ~BuilderResultPort;
        port evalAccess : EvalAccessPort;
        port storage : ~StoragePort;
        port modelServer : ~ModelServerPort;
        port web : ~WebSourcePort;
        port scholar : ~ScholarSourcePort;
        part n2_1 : N2_1_ApiAndAccounts;
        part n2_2 : N2_2_ChatAgent;
        part n2_3 : N2_3_WorkflowManagement;
        part n2_4 : N2_4_WorkflowExecution;
        part n2_5 : N2_5_VoiceSynthesis;
        interface if201 : ChatTurnLink connect n2_2.chatTurn to n2_1.chatTurn;
        interface if202a : RunWorkflowLink connect n2_4.runWorkflow to n2_2.runWorkflow;
        interface if202b : RunWorkflowLink connect n2_4.runWorkflow to n2_3.runWorkflow;
        interface if203a : WorkflowLibraryLink connect n2_3.workflowLibrary to n2_1.workflowLibrary;
        interface if203b : WorkflowLibraryLink connect n2_3.workflowLibrary to n2_2.workflowLibrary;
        interface if203c : WorkflowLibraryLink connect n2_3.workflowLibrary to n2_4.workflowLibrary;
        interface if204 : SpeechLink connect n2_5.speech to n2_2.speech;
        bind chatApi = n2_1.chatApi;
        bind graphApi = n2_1.graphApi;
        bind buildRoute = n2_1.buildRoute;
        bind builderResult = n2_1.builderResult;
        bind evalAccess = n2_4.evalAccess;
        bind storage = n2_1.storage;
        bind storage = n2_2.storage;
        bind storage = n2_3.storage;
        bind storage = n2_4.storage;
        bind modelServer = n2_4.modelServer;
        bind web = n2_4.web;
        bind scholar = n2_4.scholar;
        // HIDDEN (finding 5): web_app.py builds every part of N-2 at import time; there is no part that owns the wiring
    }

    // ------------------------------------------------ N-3 Database

    part def N3_1_StorageLayer {
        port storage : StoragePort;
        port graphTables : ~GraphTablesPort;
        port recordTables : ~RecordTablesPort;
        // HIDDEN (finding 3): storage.py:21 imports chat_log of N-2.2
    }
    part def N3_2_GraphTables { port graphTables : GraphTablesPort; }
    part def N3_3_RecordTables {
        port recordTables : RecordTablesPort;
        // HIDDEN (finding 3): MIA's chat-agent tables (history, memory, votes, ...) are defined here, beside the core tables
    }
    part def N3_Database {
        port storage : StoragePort;
        part n3_1 : N3_1_StorageLayer;
        part n3_2 : N3_2_GraphTables;
        part n3_3 : N3_3_RecordTables;
        interface if301 : GraphTablesLink connect n3_2.graphTables to n3_1.graphTables;
        interface if302 : RecordTablesLink connect n3_3.recordTables to n3_1.recordTables;
        bind storage = n3_1.storage;
    }

    // ------------------------------------------------ N-4 Evaluation and operation

    part def N4_1_Evaluation {
        port evalAccess : ~EvalAccessPort;
        // HIDDEN (finding 6): harness.py:22 imports persona, skill_digest and digest_score of N-2.2
    }
    part def N4_2_Operation {
        doc /* Compose stack, backups, shutdown: it acts on containers, not through an interface of record. Plan decides whether it needs one. */
    }
    part def N4_EvaluationAndOperation {
        port evalAccess : ~EvalAccessPort;
        part n4_1 : N4_1_Evaluation;
        part n4_2 : N4_2_Operation;
        bind evalAccess = n4_1.evalAccess;
    }

    // ------------------------------------------------ N-5 Graph app, N-6 Context-graph builder

    part def N5_GraphApp {
        port graphApi : ~GraphApiPort;
        port buildRoute : ~BuildRoutePort;
    }
    part def N6_1_BuilderWorkflow {
        port builderResult : BuilderResultPort;
        port storage : ~StoragePort;
    }
    part def N6_2_BuilderCommand { port buildRoute : ~BuildRoutePort; }
    part def N6_ContextGraphBuilder {
        port builderResult : BuilderResultPort;
        port storage : ~StoragePort;
        port buildRoute : ~BuildRoutePort;
        part n6_1 : N6_1_BuilderWorkflow;
        part n6_2 : N6_2_BuilderCommand;
        bind builderResult = n6_1.builderResult;
        bind storage = n6_1.storage;
        bind buildRoute = n6_2.buildRoute;
    }

    // ------------------------------------------------ N-0 MIA: the node tree is the part tree

    part def N0_MIA {
        port modelServer : ~ModelServerPort;   // IF-103, provider outside: the model server
        port web : ~WebSourcePort;             // IF-404, provider outside: the search engine and the web
        port scholar : ~ScholarSourcePort;     // IF-405, provider outside: the scholarly sources
        part n1 : N1_WebFrontend;
        part n2 : N2_Backend;
        part n3 : N3_Database;
        part n4 : N4_EvaluationAndOperation;
        part n5 : N5_GraphApp;
        part n6 : N6_ContextGraphBuilder;
        interface if101 : ChatApiLink connect n2.chatApi to n1.chatApi;
        interface if102a : StorageLink connect n3.storage to n2.storage;
        interface if102b : StorageLink connect n3.storage to n6.storage;
        interface if104 : GraphApiLink connect n2.graphApi to n5.graphApi;
        interface if105 : EvalAccessLink connect n2.evalAccess to n4.evalAccess;
        interface if106a : BuildRouteLink connect n2.buildRoute to n6.buildRoute;
        interface if106b : BuildRouteLink connect n2.buildRoute to n5.buildRoute;
        interface if107 : BuilderResultLink connect n6.builderResult to n2.builderResult;
        bind modelServer = n2.modelServer;
        bind web = n2.web;
        bind scholar = n2.scholar;
    }
    part mia : N0_MIA;
}

package MIA_Nodes_Cut {
    /* The proposed cut (findings.md §2; D-962 in the same program, D-963 graph pages in the core, D-964 seams only, D-965 generic
       tools in the core). Interfaces of today that end up inside the core (IF-102, IF-202, IF-203, IF-301, IF-302, IF-401, IF-402,
       IF-106, IF-107) stay as they are inside it. New boundary interfaces of the core have names only; IF numbers are Plan's. */

    item def Request;
    item def Answer;

    port def SetupPort         { in item request : Request; out item answer : Answer; }   // NEW: settings in, the core's services out (FR-115)
    port def RegistrationPort  { in item request : Request; }                             // NEW: an agent hands in its tables, functions, scorers, texts (FR-114)
    port def RunPort           { in item request : Request; out item answer : Answer; }   // today IF-202, lifted to the core's border
    port def GraphsPort        { in item request : Request; out item answer : Answer; }   // today IF-203 plus the edit semantics (FR-116)
    port def ContextPort       { in item request : Request; out item answer : Answer; }   // NEW: build a context graph, confirm, read confirmed items
    port def EvaluationPort    { in item request : Request; out item answer : Answer; }   // today IF-105, lifted
    port def StorePort         { in item request : Request; out item answer : Answer; }   // today IF-102 plus table registration; own records per agent, core records shared (D-971, FR-121)
    port def ModelAccessPort   { in item request : Request; out item answer : Answer; }   // NEW: the turn queue, profiles as a value, the switch
    port def AccessCheckPort   { in item request : Request; out item answer : Answer; }   // NEW: declared by the core, provided by the agent: who may read, who may change
    port def ChatApiPort       { in item request : Request; out item answer : Answer; }   // today IF-101
    port def GraphApiPort      { in item request : Request; out item answer : Answer; }   // today IF-104, now served by the core's graph web part
    port def BuildRoutePort    { in item request : Request; out item answer : Answer; }   // today IF-106, now served by the core's graph web part
    port def ModelServerPort   { in item request : Request; out item answer : Answer; }   // IF-103
    port def DatabaseServerPort{ in item request : Request; out item answer : Answer; }   // NEW (D-971): the shared database server, outside every agent
    port def WebSourcePort     { in item request : Request; out item answer : Answer; }   // IF-404
    port def ScholarSourcePort { in item request : Request; out item answer : Answer; }   // IF-405

    interface def SetupLink        { end provider : SetupPort;        end consumer : ~SetupPort; }
    interface def RegistrationLink { end provider : RegistrationPort; end consumer : ~RegistrationPort; }
    interface def RunLink          { end provider : RunPort;          end consumer : ~RunPort; }
    interface def GraphsLink       { end provider : GraphsPort;       end consumer : ~GraphsPort; }
    interface def ContextLink      { end provider : ContextPort;      end consumer : ~ContextPort; }
    interface def EvaluationLink   { end provider : EvaluationPort;   end consumer : ~EvaluationPort; }
    interface def StoreLink        { end provider : StorePort;        end consumer : ~StorePort; }
    interface def ModelAccessLink  { end provider : ModelAccessPort;  end consumer : ~ModelAccessPort; }
    interface def AccessCheckLink  { end provider : AccessCheckPort;  end consumer : ~AccessCheckPort; }
    interface def ChatApiLink      { end provider : ChatApiPort;      end consumer : ~ChatApiPort; }

    // ------------------------------------------------ the core: knows nothing of MIA and nothing of her web interface

    part def KokoroGraphWebPart {
        doc /* Optional (D-963, FR-120): the graph and build routes and the graph app pages. Takes the agent's access check; keeps no accounts. */
        port graphApi : GraphApiPort;
        port buildRoute : BuildRoutePort;
        port accessCheck : ~AccessCheckPort;
        port graphs : ~GraphsPort;
        port context : ~ContextPort;
    }
    part def KokoroCoreServices {
        doc /* The connector to the store: the storage layer with its rules, the file and database backends, the core tables and their schema
               files, table registration with one name space per agent and notices that carry their owner (today N-3 without the server, D-971), model access with the turn queue (today in pipeline_model and
               Communicator), workflow management and the edit semantics (today N-2.3 and part of N-2.1), execution with both runners,
               toolbox, sandbox, generic tools and the run log (today N-2.4, D-965), the context-graph builder and read_context (today N-6),
               the evaluation harness with scorers as plug-ins (today N-4.1). Inside: today's IF-102, IF-202, IF-203, IF-301, IF-302,
               IF-401, IF-402, IF-107. */
        port setup : SetupPort;
        port registration : RegistrationPort;
        port run : RunPort;
        port graphs : GraphsPort;
        port context : ContextPort;
        port evaluation : EvaluationPort;
        port store : StorePort;
        port modelAccess : ModelAccessPort;
        port modelServer : ~ModelServerPort;
        port databaseServer : ~DatabaseServerPort;
        port web : ~WebSourcePort;
        port scholar : ~ScholarSourcePort;
    }
    part def KokoroCore {
        port setup : SetupPort;
        port registration : RegistrationPort;
        port run : RunPort;
        port graphs : GraphsPort;
        port context : ContextPort;
        port evaluation : EvaluationPort;
        port store : StorePort;
        port modelAccess : ModelAccessPort;
        port graphApi : GraphApiPort;
        port buildRoute : BuildRoutePort;
        port accessCheck : ~AccessCheckPort;
        port modelServer : ~ModelServerPort;
        port databaseServer : ~DatabaseServerPort;
        port web : ~WebSourcePort;
        port scholar : ~ScholarSourcePort;
        part services : KokoroCoreServices;
        part graphWeb : KokoroGraphWebPart;
        interface graphsToWeb : GraphsLink connect services.graphs to graphWeb.graphs;
        interface contextToWeb : ContextLink connect services.context to graphWeb.context;
        bind setup = services.setup;
        bind registration = services.registration;
        bind run = services.run;
        bind graphs = services.graphs;
        bind context = services.context;
        bind evaluation = services.evaluation;
        bind store = services.store;
        bind modelAccess = services.modelAccess;
        bind graphApi = graphWeb.graphApi;
        bind buildRoute = graphWeb.buildRoute;
        bind accessCheck = graphWeb.accessCheck;
        bind modelServer = services.modelServer;
        bind databaseServer = services.databaseServer;
        bind web = services.web;
        bind scholar = services.scholar;
    }

    // ------------------------------------------------ MIA, the agent: uses the core like any other agent

    part def MiaAgent {
        doc /* Persona and calibration, Communicator (history, dreaming, emotion keyword, penalties), behaviour and speech rules, moods,
               memory records, votes, tasks and memos, the skill-run recorder and digest, voice lines and voice synthesis (today N-2.2,
               N-2.5), her skills, library data and extensions, her record tables and scorers (registered), her wiring through setup. */
        port setup : ~SetupPort;
        port registration : ~RegistrationPort;
        port run : ~RunPort;
        port graphs : ~GraphsPort;
        port context : ~ContextPort;
        port evaluation : ~EvaluationPort;
        port store : ~StorePort;
        port modelAccess : ~ModelAccessPort;
        port accessCheck : AccessCheckPort;     // MIA's owner check, handed to the core's graph web part
        port chatApi : ChatApiPort;             // the chat turn, offered to her web part (today IF-201 behind IF-101)
    }

    // ------------------------------------------------ MIA's web interface: uses MIA, and mounts the core's graph web part

    part def MiaWeb {
        doc /* Today N-1 and N-2.1 without the graph routes: pages, accounts and sessions, sockets, audio routing, presets and gestures,
               character, TLS proxy, start-up; plus N-4.2 operation. The graph app pages are the core's (D-963); MiaWeb mounts them behind her login. */
        port chatApi : ~ChatApiPort;
    }

    part def N0_MIA_Cut {
        port modelServer : ~ModelServerPort;
        port databaseServer : ~DatabaseServerPort;   // outside MIA: shared by every agent on the host (D-971)
        port web : ~WebSourcePort;
        port scholar : ~ScholarSourcePort;
        part core : KokoroCore;
        part agent : MiaAgent;
        part webPart : MiaWeb;
        interface setupLink : SetupLink connect core.setup to agent.setup;
        interface registrationLink : RegistrationLink connect core.registration to agent.registration;
        interface runLink : RunLink connect core.run to agent.run;
        interface graphsLink : GraphsLink connect core.graphs to agent.graphs;
        interface contextLink : ContextLink connect core.context to agent.context;
        interface evaluationLink : EvaluationLink connect core.evaluation to agent.evaluation;
        interface storeLink : StoreLink connect core.store to agent.store;
        interface modelAccessLink : ModelAccessLink connect core.modelAccess to agent.modelAccess;
        interface accessCheckLink : AccessCheckLink connect agent.accessCheck to core.accessCheck;
        interface chatLink : ChatApiLink connect agent.chatApi to webPart.chatApi;
        bind modelServer = core.modelServer;
        bind databaseServer = core.databaseServer;
        bind web = core.web;
        bind scholar = core.scholar;
        // the browser reaches core.graphApi and core.buildRoute through MiaWeb's server; one origin, one session (today IF-104, IF-106)
    }
    part miaCut : N0_MIA_Cut;
}
