# AI Rules for this App

## Tech Stack (5‑10 bullet points)

- **React** with **TypeScript** – the core UI framework.
- **React Router** – for client‑side routing; keep all routes in `src/App.tsx`.
- **Tailwind CSS** – utility‑first styling; use Tailwind classes for layout, spacing, colors, etc.
- **shadcn/ui** – pre‑built UI components; always prefer these over custom components when possible.
- **lucide-react** – icon library; use for all SVG icons.
- **Radix UI** – underlying primitives for accessible components (already included via shadcn/ui).
- **React Hook Form** – form management (if needed, follow the project's existing patterns).
- **Zod** – schema validation (often used alongside React Hook Form).
- **Axios or fetch** – for API calls; keep the pattern consistent with existing code.
- **ESLint + Prettier** – code quality and formatting; enforce via the project's existing config.

## Library Usage Rules

| Library | When to Use | Rules / Guidelines |
|---------|-------------|--------------------|
| **shadcn/ui** | Any UI component (buttons, inputs, dialogs, etc.) | Import pre‑built components directly; do **not** rewrite their internal markup. Create a new component only if the existing one cannot be customized via Tailwind props. |
| **Tailwind CSS** | Styling of all UI elements | Use Tailwind utility classes for layout, spacing, colors, and responsive design. Avoid writing custom CSS unless absolutely necessary; when you do, keep it scoped to a component and use CSS modules or `styled` if the project uses styled‑components. |
| **lucide-react** | All icons (including custom ones) | Import icons from `lucide-react` (e.g., `<Search />`). Do not add other icon packages unless a specific need arises. |
| **React Router** | Page routing | Keep all route definitions in `src/App.tsx`. Use `path`‑based routes; avoid programmatic navigation outside `<Link>` or `<Navigate>`. |
| **TypeScript** | Type safety across the codebase | All new files must be `.tsx`. Use explicit types for props, state, and function returns. Prefer `interface` over `type` for object shapes. |
| **React Hook Form** | Form handling | If the app needs forms, use React Hook Form together with Zod for validation. Do not mix uncontrolled components with controlled state unnecessarily. |
| **Zod** | Schema validation | Define validation schemas with Zod and pass them to React Hook Form via `zResolver`. Keep schemas close to the form component. |
| **Axios / fetch** | API communication | Use the existing axios instance (or native fetch) established in the project. Centralize error handling and interceptors in a single utils file. |
| **ESLint / Prettier** | Code quality | Run `pnpm lint` and `pnpm format` before committing. Do not disable rules to fit personal style; adjust the config if a genuine conflict arises. |

## General Directives

- **Keep it simple** – only add libraries or features when they solve a clear problem.
- **One source of truth** – avoid duplicating state or logic; lift state up to the nearest common ancestor.
- **Component boundaries** – each component in `src/components/` should have a single responsibility and accept data via props.
- **Page‑component pattern** – pages live in `src/pages/` and are rendered by React Router; they may compose components from `src/components/`.
- **No global CSS** – prefer Tailwind utilities; if truly needed, add a scoped CSS file and import it only where used.

*These rules are meant to evolve as the project grows. When in doubt, consult the existing codebase patterns or ask for guidance.*