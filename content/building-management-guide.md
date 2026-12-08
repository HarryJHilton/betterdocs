<h1>Updated Building Management System: A Practical User Guide</h1>

# Updated Building Management System: A Practical User Guide

> [!NOTE]
> Tested on iPad and desktop/browser using examples from the author's own city. The controls are functionally equivalent, although the layout differs and desktop hover states provide additional explanatory information. Your buildings, upgrade levels, kits and available options will differ.

:::image-comparison
![[FOE/Building-Management/IMG_1629.webp]]
![[FOE/Building-Management/S0001.webp]]
:::

## Introduction: Building Management has changed more than one screen

The updated Building Management System brings together several jobs that previously meant moving backwards and forwards between the city, individual buildings and Inventory.

The most useful change is not simply the addition of a Building Management window. The new system gives you different ways to start depending on the question you are trying to answer.

You can start with your **city** to see what can currently be upgraded, start with an **Inventory item** to find out whether it has an available use, or start with a **particular building** to understand its upgrade path, what you already own and what you still need.

For players with mature cities and years of event buildings, upgrade kits, Selection Kits and fragments, this can remove a considerable amount of trial and error.

This guide concentrates on the practical questions:

- **What can I upgrade in my city?**
- **Can I use this particular kit or Inventory item?**
- **What versions of this building do I already have?**
- **What do I still need to complete its progression?**
- **Where is the building in my city?**
- **What opportunities are sitting unused in Inventory?**

> [!NOTE]
> **Scope:** Great Buildings are not included in the updated Building Management system covered by this guide.

:::functions

:::function CITY
## Start with the City: What can I upgrade?

Use **Build → Upgrade** when the question begins with the city rather than with a particular item in Inventory.

The Upgrade view changes the city into a visual selection view. Buildings and other objects that currently have an available upgrade can be identified in their actual locations.

This is useful when you know that upgrade opportunities exist but do not necessarily know which Inventory item, Selection Kit or building family is involved.

**Use this route when you want to:**

- see which buildings can currently be upgraded;
- locate those buildings in the city;
- start with the opportunity rather than search Inventory first.

### Route

```mermaid
flowchart TD
    C["CITY"] --> B["BUILD"]
    B --> U["UPGRADE"]
    U --> A["AVAILABLE TARGET"]
```

> [!NOTE]
> The City route answers **“What can I upgrade?”** It does not by itself tell you everything you own or everything needed to complete a building's progression.
:::

:::function INVENTORY
## Start with Inventory: What can I use?

Use Inventory when the question begins with a particular kit, fragment or other building-related item that you already own.

The **hammer** provides an important distinction. An item associated with an upgrade opportunity may relate to something already in the city, while another available item may represent a building or opportunity that has not yet been deployed.

This makes Inventory useful for discovering opportunities that are easy to overlook, particularly in an established city with material accumulated over many events.

**Use this route when you want to:**

- investigate a particular Inventory item;
- determine whether the item has a current use;
- distinguish an existing upgrade target from an undeployed opportunity;
- identify useful material that has been sitting unused.

### Route

```mermaid
flowchart TD
    I["INVENTORY"] --> H["HAMMER"]
    H --> E["EXISTING TARGET"]
    H --> O["UNDEPLOYED OPPORTUNITY"]
```

> [!IMPORTANT]
> **Available does not mean “use it”.**
>
> Finding that an item can be used is evidence of an opportunity, not necessarily a recommendation to use it immediately.
:::

:::function BUILDING MANAGEMENT
## Start with Building Management: What do I own and what do I still need?

Use Building Management when the question concerns a particular building or building family and you need a broader picture than the City or Inventory views provide.

Building Management brings together information that helps you understand the building's progression and your current position within it.

The useful views include:

- **In City** — see versions of the building currently placed in the city.
- **Full Upgrade Path** — examine the building's available progression.
- **Needed for one full building** — see what is required to complete one progression.
- **Matching Inventory** — identify relevant material you already hold.
- **View** — return to the city when you need to locate the relevant building.

This is the route to use when the question has moved beyond **“Can I upgrade this?”** to **“What do I actually have, and what would I need to do next?”**

### Route

```mermaid
flowchart TD
    BM["BUILDING MANAGEMENT"] --> IC["IN CITY"]
    BM --> FP["FULL UPGRADE PATH"]
    BM --> NF["NEEDED FOR ONE FULL BUILDING"]
    BM --> MI["MATCHING INVENTORY"]
    IC --> V["VIEW"]
    FP --> V
    NF --> V
    MI --> V
```

> [!TIP]
> City, Inventory and Building Management are not competing ways of doing the same job. Each answers a different part of the problem. Moving between them can turn an apparent upgrade opportunity into an informed decision.
:::

:::

:::decision

## What do I want to do with this opportunity?

The three routes help you identify and understand an opportunity. The next question is what you actually want to do with it.

- **USE NOW** — act on the opportunity now.
- **KEEP** — retain the item or building deliberately.
- **UNDECIDED** — leave it unchanged until you have enough information.
- **SAVE FOR FUTURE** — retain it for a later upgrade, future event or later city development.

> [!IMPORTANT]
> An available action is not automatically the right action. The Building Management tools provide information; the decision remains yours.

:::

## Worked example: Following Camelot towards Pendragon

The Camelot set provides a useful example of how the different Building Management views can work together.

A player may already have part of the Camelot progression in the city while also holding related buildings, upgrade material or fragments in Inventory. The important question is therefore not simply **“Can I upgrade something?”**, but **“What do I already have, what can I build towards, and do I want to act now?”**

:::progression

## Progression Path

:::step Building Management
### Identify the opportunity

The investigation can begin from any of the three routes described above: **City**, **Inventory** or **Building Management**.

Discovering an available opportunity is the beginning of the investigation, not automatically a reason to act.
:::

:::step Progression
### Follow the Camelot upgrade path

Use **Full Upgrade Path** to examine how the Camelot set develops towards **Pendragon**.

This changes the question from **“Can I use this item?”** to **“Where does this item fit into the progression I am building?”**
:::

:::step Inventory
### Compare what you already hold

Use **In City**, **Matching Inventory** and **Needed for one full building** to distinguish between:

- what is already deployed in the city;
- relevant material held in Inventory;
- what is still required to continue the progression.

Material sitting unused in Inventory can therefore be considered in the context of the complete Camelot progression rather than in isolation.
:::

:::step City
### Locate the relevant building

When the investigation identifies something already deployed, use **View** to return to the relevant building in the city.

This is particularly useful in a developed city where recognising an opportunity and remembering exactly where the corresponding building is located are two separate problems.
:::

:::step Decision
### Decide what to do

Understanding the opportunity does not mean it should automatically be used.

Return to the four choices:

**USE NOW | KEEP | UNDECIDED | SAVE FOR FUTURE**
:::

:::

:::image-comparison
![[FOE/Building-Management/IMG_1632.webp]]
![[FOE/Building-Management/S0002.webp]]
:::

> [!TIP]
> Building Management helps establish what is possible. It does not decide what is strategically right for your city.
