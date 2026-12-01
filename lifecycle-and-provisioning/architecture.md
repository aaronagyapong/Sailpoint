# Architecture & Process Diagrams

## 1. Component architecture

How identity data flows from the authoritative HR source through ISC into downstream target applications.

```mermaid
flowchart LR
    HR["HRMS\n(authoritative source)"] -->|aggregate| IP["Identity Profile\n(attribute mapping + correlation)"]
    IP --> ID["Identity"]
    ID --> LS["Lifecycle State\nengine"]
    LS -->|triggers| WF["Workflows"]
    ID --> AM["Access Model\n(Access Profiles / Roles)"]
    WF --> AM
    AM -->|provisioning| AD["Active Directory"]
    AM -->|SCIM| SAAS["Downstream SaaS App"]
    WF -->|notify| MGR["Manager / IT Security"]
```

## 2. Joiner / Mover / Leaver lifecycle states

```mermaid
stateDiagram-v2
    [*] --> Prehire
    Prehire --> Active: Hire date reached
    Active --> LeaveOfAbsence: LOA start
    LeaveOfAbsence --> Active: Return from leave
    Active --> Active: Department / job change (Mover)
    Active --> Terminated: Termination date reached
    LeaveOfAbsence --> Terminated: LOA exceeds policy window
    Terminated --> Active: Rehire (same identity)
    Terminated --> [*]: Identity purged (retention policy)
```

## 3. Provisioning sequence — new hire (Joiner)

```mermaid
sequenceDiagram
    participant HR as HRMS
    participant ISC as Identity Security Cloud
    participant WF as Workflow Engine
    participant AD as Active Directory
    participant APP as Downstream App (SCIM)

    HR->>ISC: New employee record (aggregation)
    ISC->>ISC: Correlate identity, evaluate lifecycle state = Active
    ISC->>WF: Trigger "Identity Attribute Changed" (lifecycle state)
    WF->>ISC: Resolve birthright access profiles
    WF->>AD: Provision AD account + birthright groups
    WF->>APP: SCIM create user + entitlements
    WF->>HR: (optional) Notify manager, send welcome email
```

*Worked example: Jason Stewart (E-10492), hired into IT — see [`design/05-workflow-automation.md`](./design/05-workflow-automation.md#workflow-1--joiner-prehire--active).*

## 4. Provisioning sequence — termination (Leaver)

```mermaid
sequenceDiagram
    participant HR as HRMS
    participant ISC as Identity Security Cloud
    participant WF as Workflow Engine
    participant AD as Active Directory
    participant APP as Downstream App (SCIM)

    HR->>ISC: Termination date set
    ISC->>ISC: Lifecycle state -> Terminated
    ISC->>WF: Trigger "Identity Attribute Changed" (lifecycle state)
    WF->>AD: Disable account immediately
    WF->>APP: SCIM disable/deprovision entitlements
    WF->>ISC: Schedule delete after retention window (e.g. 30 days)
    WF->>HR: Notify manager + IT security
```

*Worked example: Michael Fowler (E-30788), leaving Administrators and User — see [`design/05-workflow-automation.md`](./design/05-workflow-automation.md#workflow-3--leaver--terminated).*
