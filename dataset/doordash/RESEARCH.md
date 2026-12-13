# DoorDash layout research

Research performed before implementation, November 18, 2026. This is a fictional offline reconstruction of selected consumer workflows, not a pixel-identical current DoorDash release. Regional differences, experiments, membership eligibility and business-account features can change the actual interface.

## Sources inspected

1. [DoorDash public restaurant discovery](https://www.doordash.com/restaurants-near-me/): restaurant cards with distance, delivery estimate, ratings/counts, delivery-fee messaging, popular items and food images.
2. [Public DoorDash store page](https://www.doordash.com/store/yalla-burgers-%26-wings-halal-%28trinity%29-austin-23230101/): left navigation, address and cart header, store-specific search, Store Info, menu categories, Full Menu hours, Delivery/Pickup/Group Order. The retrieved store was inactive; the closed-store scenario models that condition with fictional copy.
3. [DoorDash for Business Employee Welcome Guide, September 2025](https://assets.ctfassets.net/trvmqu12jq2l/3E0BPzAeIu3Fw4TxsqlYHJ/4fe63100c7a80b76b3d6d11fedbc0849/DDfB_Employee_Welcome_Guide__September_2025.pdf): downloaded and visually inspected desktop screenshots on PDF pages 20 and 26. Page 20 shows cuisine shortcuts, persistent left navigation, discovery carousels, the store menu and adjacent cart. Page 26 shows shipping details, delivery speed choices, delivery instructions, payment methods, order summary, fees and Dasher tip. Pages 42–43 document group payment options, deadlines, automatic checkout, confirmation and invitation links. Business-only meal budgets are intentionally not represented as universal consumer features.
4. [Customer substitution preferences](https://help.doordash.com/en-us/consumers/article/what-are-customer-substitution-preferences): Go with Similar Item, Pre-Select Substitutes, Refund this item, Contact Me.
5. [Grocery orders](https://help.doordash.com/en-us/consumers/article/doordash-customer-grocery-orders): distinct grocery shopping and item-availability workflow.
6. [Special instructions](https://help.doordash.com/consumers/s/article/Can-I-specify-special-instructions-for-my-order): preferences and special-instruction input.
7. [Order tracking](https://help.doordash.com/consumers/s/article/Customer-Where-is-my-order): status tracking and order Help entry.

## Evidence to template mapping

| Template | Layout decision | Evidence / approximation |
|---|---|---|
| discover | Cuisine shortcut strip, filter chips, multiple restaurant collections, left navigation | Public discovery + guide p20; responsive grid is an approximation of carousel collections |
| restaurant_results | Vertical merchant results with filter rail | Public merchant metadata; rail composition is an offline approximation |
| store_menu | Store information column, categorized two-column menu, adjacent cart and upsells | Public store + guide p20 |
| item_customizer | Product image/details opposite a scrollable required-options form | Special-instruction workflow; standalone desktop arrangement is inferred |
| store_reviews | Rating distribution, independently scrolling reviews, most-liked items | Restaurant ratings are sourced; review composition and prose are synthetic |
| grocery_aisle | Aisle rail, compact product grid, availability preferences | Grocery and substitution help; original package illustrations |
| dashmart | Convenience promotion hero and essentials grid | DashMart appears in official navigation; exact merchandising is synthetic |
| group_setup | Payment responsibility and deadline setup opposite explanatory panel | Guide pp42–43; availability may vary |
| group_lobby | Invite link, participant item list, host summary | Guide pp42–43; participant updates are simulated |
| checkout | Shipping/payment sequence plus separate totals/tip column | Visually inspected guide p26 |
| order_tracker | Status timeline, Dasher contact and illustrative route map | Official tracker help; map geometry is original fictional artwork |
| order_history | Order receipts/reorder cards and order-specific support drawer | Official order help; history arrangement is inferred |
| dashpass | Membership hero, plan selection and benefit cards | Guide pp25–26 fee benefits; plan prices are illustrative, not a verified offer |
| account_addresses | Settings navigation and editable saved-address cards | Account/address navigation evidence; layout is inferred |

## Synthetic fixtures

Cookie dialogs, advertising messages, notification prose, participant data, the simulated Chrome frame, pointer positions, responsive breakpoints and error messages are dataset fixtures. Advertisements are labeled Sponsored / Advertisement and are fictional. Their frequency is intentionally increased to satisfy the requested dataset diversity; this does not assert that DoorDash places ads on each of these real surfaces.

`assets/SOURCES.json` records public DoorDash product-photo URLs used for illustrative food imagery. Those images retain their owners' rights; no ownership or open license is claimed. They are illustrative, not exact photos of the Faker-generated merchants or menu items. Grocery packaging and maps are original CSS artwork. No external network requests are made when templates render.

Only annotation/button primitives were reused from the project. DoorDash page markup, content schema, state inventory, layout CSS and workflow-specific popup contents were authored for this pack. This is selected coverage, not a claim to simulate every DoorDash screen.
