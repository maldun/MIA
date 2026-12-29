/*
 * G-V4.CHATPIPE, context view and overall architecture (Explore, 2026-12-29): the chat as one system with its big parts,
 * the users and the owner, the model server, the machine's sensors, the persona and context graphs, and the requirements
 * with their satisfy links. Technology free: no ports beyond the item flows, no behaviour, no budgets.
 * Untrusted inputs: user messages (TB-user), history (TB-history), persona and context entries (TB-edit, TB-context).
 * Trusted numbers: machine readings (TB-machine, new).
 */
package ChatPipeContext {
    item def UserMessage;
    port def UserMessagePort { in item flowing : UserMessage; }
    item def SpokenAnswer;
    port def SpokenAnswerPort { out item flowing : SpokenAnswer; }
    item def GraphEdit;
    port def GraphEditPort { in item flowing : GraphEdit; }
    item def PersonaEntries;
    port def PersonaEntriesPort { in item flowing : PersonaEntries; }
    item def ContextEntries;
    port def ContextEntriesPort { in item flowing : ContextEntries; }
    item def MachineReadings;
    port def MachineReadingsPort { in item flowing : MachineReadings; }
    item def ModelAnswer;
    port def ModelAnswerPort { in item flowing : ModelAnswer; }
    item def RunRecord;
    port def RunRecordPort { out item flowing : RunRecord; }

    part def User;
    part def Owner;
    part def ModelServer;
    part def MachineSensors;

    requirement def RunsWhatIsShown      { doc /* FR-143 */ }
    requirement def FittingKindOfAnswer  { doc /* FR-144 */ }
    requirement def StreamedAndSpoken    { doc /* FR-145 */ }
    requirement def FitsTheWindow        { doc /* FR-146 */ }
    requirement def ConfirmedContextOnly { doc /* FR-147 */ }
    requirement def PersonaFromEntries   { doc /* FR-148 */ }
    requirement def PersonaEditedByUsers { doc /* FR-149 */ }
    requirement def RealReadings         { doc /* FR-150 */ }
    requirement def InternetPerSession   { doc /* FR-151, later */ }
    requirement def FirstWordsAsToday    { doc /* NFR-043 */ }
    requirement def HungServerMessage    { doc /* NFR-044 */ }
    requirement def EntriesStayData      { doc /* NFR-045 */ }
    requirement def FitsTheMachine       { doc /* NFR-046 */ }
    requirement def TodaysChatKept       { doc /* NFR-047 */ }

    part def ChoosingTheKindOfAnswer { doc /* rules; a pending question takes the answer */ }
    part def Answering               { doc /* the answer of the chosen kind, shown and spoken as written, per-turn effects */ }
    part def PersonaLookup           { doc /* persona entries that fit the conversation */ }
    part def MachineReading          { doc /* temperature, fan, load; read only */ }
    part def FittingTheWindow        { doc /* persona, memory, context, history within the window; confirmed context */ }
    part def RunningSkills           { doc /* the core runs the chat graph; the old way removed at the end */ }

    part def ChatSystem {
        in port messages : UserMessagePort;
        out port answers : SpokenAnswerPort;
        in port edits : GraphEditPort;
        in port persona : PersonaEntriesPort;
        in port context : ContextEntriesPort;
        in port readings : MachineReadingsPort;
        in port model : ModelAnswerPort;
        out port records : RunRecordPort;

        part choosing : ChoosingTheKindOfAnswer;
        part answering : Answering;
        part personaLookup : PersonaLookup;
        part body : MachineReading;
        part fitting : FittingTheWindow;
        part running : RunningSkills;
    }

    part context {
        part user : User;
        part owner : Owner;
        part server : ModelServer;
        part sensors : MachineSensors;
        part system : ChatSystem;
    }

    requirement fr143 : RunsWhatIsShown;
    requirement fr144 : FittingKindOfAnswer;
    requirement fr145 : StreamedAndSpoken;
    requirement fr146 : FitsTheWindow;
    requirement fr147 : ConfirmedContextOnly;
    requirement fr148 : PersonaFromEntries;
    requirement fr149 : PersonaEditedByUsers;
    requirement fr150 : RealReadings;
    requirement fr151 : InternetPerSession;
    requirement nfr043 : FirstWordsAsToday;
    requirement nfr044 : HungServerMessage;
    requirement nfr045 : EntriesStayData;
    requirement nfr046 : FitsTheMachine;
    requirement nfr047 : TodaysChatKept;

    satisfy fr143 by context.system.answering;
    satisfy fr143 by context.system.running;
    satisfy fr144 by context.system.choosing;
    satisfy fr145 by context.system.answering;
    satisfy fr146 by context.system.fitting;
    satisfy fr147 by context.system.fitting;
    satisfy fr148 by context.system.personaLookup;
    satisfy fr149 by context.system.personaLookup;
    satisfy fr150 by context.system.body;
    satisfy fr151 by context.system.choosing;
    satisfy nfr043 by context.system.answering;
    satisfy nfr044 by context.system.answering;
    satisfy nfr045 by context.system.body;
    satisfy nfr045 by context.system.choosing;
    satisfy nfr046 by context.system;
    satisfy nfr047 by context.system.answering;
}
