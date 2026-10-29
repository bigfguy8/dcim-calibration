# AI Rules for this React Application

## Tech Stack (5‑10 bullet points)

- **React** – UI library; functional components with hooks.
- **TypeScript** – Strong typing across the codebase.
- **React Router** – Client‑side routing; keep all routes in `src/App.tsx`.
- **shadcn/ui** – Pre‑built, accessible UI components (buttons, dialogs, forms, etc.).
- **Tailwind CSS** – Utility‑first styling; use Tailwind classes for layout, spacing, colors, and responsive design.
- **lucide-react** – Icon set; import icons from `lucide-react` as needed.
- **Radix UI** – Underlying primitives for shadcn/ui; no direct usage required, but components rely on it.
- **Vite** – Fast development server and build tool (configured by the scaffold).
- **ESLint + Prettier** – Code linting and formatting (project‑specific config).
- **Node.js / npm** – Runtime and package management; keep `node_modules` intact and avoid unnecessary reinstalls.

## Library Usage Rules

| Category | What to Use | When to Avoid / Notes |
|----------|-------------|-----------------------|
| **UI Components** | Import components from **shadcn/ui** (e.g., `Button`, `Dialog`, `Input`, `Card`). | Do **not** re‑implement these components from scratch; if you need a variation, extend the existing shadcn component or create a thin wrapper. |
| **Styling** | Use **Tailwind CSS** classes for all presentational concerns (spacing, colors, typography, responsive breakpoints). | Do not write custom CSS files for layout; keep global CSS minimal and only for base resets or third‑party overrides. |
| **Icons** | Use icons from **lucide-react** (`import { Home } from "lucide-react"`). | Do not bring in other icon packs unless absolutely necessary; if you do, add the package via `add_dependency` and update the import map. |
| **Routing** | Declare routes in **`src/App.tsx`** using `RouterProvider` + `createBrowserRouter`. | Do not split route definitions across multiple files; keep the router config centralized. |
| **State Management** | Prefer React local state (`useState`, `useReducer`) or simple context; avoid heavyweight state libraries unless a clear need arises. | Do not add Redux or Zustand without a justified reason; keep complexity low. |
| **Forms** | Use **shadcn/ui** form components combined with **React Hook Form** (already available). | Do not manage form state manually with `useState` for complex forms; leverage Hook Form's `register` and `handleSubmit`. |
| **Icons & Images** | Import static images from `src/assets/`; use `src/pages/Index.tsx` as the entry point for any page‑specific assets. | Do not import large image files directly in components without optimizing; use Tailwind's `object-cover`, `w-full`, etc. |
| **Dependencies** | Before adding a new npm package, check if the functionality can be achieved with existing libraries (shadcn/ui, lucide-react, Tailwind). | Do not `add_dependency` for trivial utilities; prefer vanilla JS or CSS solutions. |
| **Type Safety** | Keep TypeScript types for props, context values, and router routes. | Do not use `any` unless absolutely necessary; if you must, add a comment explaining why. |
| **Testing** | Write unit tests with **Vitest** and component tests with **React Testing Library** if the project includes a test setup. | Do not add test files unless the request explicitly asks for verification. |

## Quick Reference Checklist

- ✅ Use **shadcn/ui** components for UI.
- ✅ Style with **Tailwind** classes.
- ✅ Import icons from **lucide-react**.
- ✅ Keep routes in **`src/App.tsx`**.
- ✅ Avoid custom CSS; use Tailwind for everything.
- ✅ Minimize extra npm packages.
- ✅ Keep TypeScript types explicit.

*Follow these rules to keep the codebase consistent, maintainable, and easy to extend.*