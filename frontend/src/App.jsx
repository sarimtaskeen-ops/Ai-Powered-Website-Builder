import { useEffect, useRef, useState } from "react";
import "./App.css";

const previewBaseStyles = String.raw`
:root {
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  color: #202820;
  background: #f6f5f0;
  font-synthesis: none;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  --preview-ink: #202820;
  --preview-muted: #687267;
  --preview-paper: #fffefa;
  --preview-line: #e4e6de;
  --preview-accent: #346b50;
  --preview-accent-dark: #244e39;
}
*, *::before, *::after { box-sizing: border-box; }
html { min-width: 320px; scroll-behavior: smooth; }
body { margin: 0; min-width: 320px; background: #f6f5f0; color: var(--preview-ink); }
body, button, input, textarea, select { font: inherit; }
a { color: inherit; text-decoration: none; }
a:hover { color: var(--preview-accent); }
nav, header { display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; width: min(100% - 3rem, 1200px); margin-inline: auto; padding-block: 1.2rem; }
nav, .navbar { border-bottom: 1px solid var(--preview-line); }
nav ul, nav ol, header ul, header ol { display: flex; align-items: center; flex-wrap: wrap; gap: 1.25rem; margin: 0; padding: 0; list-style: none; }
nav a, header a { color: var(--preview-muted); font-size: .92rem; font-weight: 550; transition: color .18s ease; }
nav a:hover, header a:hover { color: var(--preview-accent); }
main, .main-content { width: min(100% - 3rem, 1200px); margin-inline: auto; }
main > section, .main-content > section { margin-block: 2rem; }
main > section:first-child, .main-content > section:first-child { padding-block: clamp(3.5rem, 9vw, 7rem); }
h1, h2, h3, p { margin-top: 0; }
h1 { max-width: 15ch; font-size: clamp(2.5rem, 7vw, 5.8rem); line-height: .98; letter-spacing: -.065em; }
h2 { font-size: clamp(1.8rem, 4vw, 3rem); line-height: 1.08; letter-spacing: -.045em; }
h3 { font-size: 1.12rem; letter-spacing: -.02em; }
p { color: var(--preview-muted); line-height: 1.75; }
.home { position: relative; overflow: hidden; padding: clamp(2.5rem, 7vw, 6rem) !important; border: 1px solid #e3e8dd; border-radius: 1.5rem; background: linear-gradient(125deg, #e8eee4, #f1eee5 72%, #e7eee9); }
.home h1 { max-width: 11ch; }
.home p { max-width: 38rem; font-size: 1.08rem; }
.shop > h2, .cart > h2 { margin-bottom: 1.5rem; }
.product-grid, .products-grid, [class*="product-grid"] { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr)); gap: 1.25rem; }
.product-card, [class*="product-card"], .card { overflow: hidden; padding: 1rem; border: 1px solid var(--preview-line); border-radius: 1.15rem; background: var(--preview-paper); box-shadow: 0 12px 34px rgb(34 47 35 / 6%); transition: transform .2s ease, box-shadow .2s ease; }
.product-card:hover, [class*="product-card"]:hover, .card:hover { transform: translateY(-3px); box-shadow: 0 18px 40px rgb(34 47 35 / 10%); }
.product-card img, [class*="product-card"] img, .card img { width: 100%; aspect-ratio: 4 / 3; margin-bottom: 1rem; background: #edf0e9; }
.product-detail { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: start; gap: clamp(1.5rem, 5vw, 4rem); }
.product-detail img { width: 100%; background: #edf0e9; }
.gallery { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: .75rem; }
.gallery img { width: 100%; aspect-ratio: 1; background: #edf0e9; }
.btn, button, [type="submit"] { display: inline-flex; align-items: center; justify-content: center; min-height: 2.9rem; padding: .75rem 1.15rem; border: 1px solid var(--preview-accent); border-radius: 999px; background: var(--preview-accent); color: #fff; font-weight: 650; cursor: pointer; transition: background .18s ease, transform .18s ease; }
.btn:hover, button:hover, [type="submit"]:hover { transform: translateY(-1px); background: var(--preview-accent-dark); color: #fff; }
button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible, select:focus-visible { outline: 3px solid #a6c9ad; outline-offset: 3px; }
button:disabled { cursor: not-allowed; opacity: .55; }
input, textarea, select { width: 100%; padding: .8rem .95rem; border: 1px solid var(--preview-line); border-radius: .75rem; background: var(--preview-paper); color: var(--preview-ink); }
form { display: grid; gap: 1rem; max-width: 42rem; }
footer { margin-top: 5rem; padding: 2rem max(1.5rem, calc((100% - 1200px) / 2)); border-top: 1px solid var(--preview-line); color: var(--preview-muted); }
@media (max-width: 640px) {
  nav, header { width: min(100% - 2rem, 1200px); align-items: flex-start; flex-direction: column; gap: .75rem; }
  nav ul, nav ol, header ul, header ol { gap: .8rem; }
  main, .main-content { width: min(100% - 2rem, 1200px); }
  .product-detail { grid-template-columns: 1fr; }
  main > section:first-child, .main-content > section:first-child { padding-block: 3rem; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { scroll-behavior: auto !important; transition-duration: .01ms !important; animation-duration: .01ms !important; }
}
`;

function createPreviewDocument(appCode) {
  const safeAppCode = appCode
    .replace(/<\/script/gi, "<\\/script")
    .replace(/\bBrowserRouter\b/g, "MemoryRouter");
  const serializedCode = JSON.stringify(safeAppCode).replace(/</g, "\\u003c");

  return `<!doctype html>
<html>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <style>${previewBaseStyles}</style>
    <script>
      window.showPreviewError = (message) => {
        window.previewLoadError = message;
        const error = document.getElementById("preview-error");
        if (error) {
          error.hidden = false;
          error.textContent = message;
        }
      };
      window.addEventListener("error", (event) => {
        window.showPreviewError("Preview error: " + event.message);
      });
      window.addEventListener("unhandledrejection", (event) => {
        window.showPreviewError("Preview error: " + event.reason);
      });
      try {
        const storage = new Map();
        Object.defineProperty(window, "localStorage", {
          configurable: true,
          value: {
            getItem: (key) => storage.get(String(key)) ?? null,
            setItem: (key, value) => storage.set(String(key), String(value)),
            removeItem: (key) => storage.delete(String(key)),
            clear: () => storage.clear(),
          },
        });
      } catch (error) {
        window.showPreviewError("Preview setup error: " + error.message);
      }
    </script>
    <script
      src="https://unpkg.com/react@18.3.1/umd/react.development.js"
      onerror="window.showPreviewError('Preview could not load React. Check your internet connection.')"
    ></script>
    <script
      src="https://unpkg.com/react-dom@18.3.1/umd/react-dom.development.js"
      onerror="window.showPreviewError('Preview could not load React DOM. Check your internet connection.')"
    >    </script>
    <script
      src="https://unpkg.com/@babel/standalone@7.28.4/babel.min.js"
      onerror="window.showPreviewError('Preview could not load its JSX compiler. Check your internet connection.')"
    ></script>
  </head>
  <body>
    <div id="root"></div>
    <p
      id="preview-error"
      hidden
      style="margin: 16px; padding: 12px; color: #991b1b; background: #fee2e2; font: 14px system-ui, sans-serif;"
    ></p>
    <script>
      window.showPreviewError = (message) => {
        window.previewLoadError = message;
        const error = document.getElementById("preview-error");
        if (error) {
          error.hidden = false;
          error.textContent = message;
        }
      };
      if (window.previewLoadError) {
        window.showPreviewError(window.previewLoadError);
      }

      try {
        if (!window.React || !window.ReactDOM || !window.Babel) {
          throw new Error("A required preview runtime could not be loaded. Check your internet connection.");
        }

        const routerContext = React.createContext(null);
        const routeContext = React.createContext({ params: {} });
        const Route = () => null;
        const MemoryRouter = ({ children }) => {
          const [pathname, setPathname] = React.useState(
            () => window.location.hash.slice(1) || "/"
          );
          React.useEffect(() => {
            const updatePath = () => setPathname(window.location.hash.slice(1) || "/");
            window.addEventListener("hashchange", updatePath);
            return () => window.removeEventListener("hashchange", updatePath);
          }, []);
          const navigate = React.useCallback((path) => {
            window.location.hash = path;
          }, []);
          return React.createElement(
            routerContext.Provider,
            { value: { pathname, navigate } },
            children
          );
        };
        const Routes = ({ children }) => {
          const { pathname } = React.useContext(routerContext);
          const route = React.Children.toArray(children).map((child) => {
            const path = child.props.path || "*";
            if (path === "*") {
              return { child, params: {}, fallback: true };
            }
            const parameterNames = [];
            const pattern = path.split("/").map((segment) => {
              if (segment.startsWith(":")) {
                parameterNames.push(segment.slice(1));
                return "([^/]+)";
              }
              return segment.split("").map((character) =>
                "^$.*+?()[]{}|".includes(character) ? "\\\\" + character : character
              ).join("");
            }).join("/");
            const match = pathname.match(new RegExp("^" + pattern + "/?$"));
            if (!match) {
              return null;
            }
            const params = Object.fromEntries(parameterNames.map((name, index) => [
              name,
              decodeURIComponent(match[index + 1]),
            ]));
            return { child, params, fallback: false };
          }).find((match) => match && !match.fallback) ||
            React.Children.toArray(children).map((child) => {
              return (child.props.path || "*") === "*"
                ? { child, params: {}, fallback: true }
                : null;
            }).find(Boolean);
          return route
            ? React.createElement(
                routeContext.Provider,
                { value: { params: route.params } },
                route.child.props.element || null
              )
            : null;
        };
        const Navigate = ({ to = "/" }) => {
          const { navigate } = React.useContext(routerContext);
          React.useEffect(() => {
            navigate(to);
          }, [navigate, to]);
          return null;
        };
        const Link = ({ to = "/", children, onClick, ...props }) =>
          React.createElement("a", {
            ...props,
            href: "#" + to,
            onClick: (event) => {
              onClick?.(event);
              if (!event.defaultPrevented) {
                event.preventDefault();
                window.location.hash = to;
              }
            },
          }, children);
        const NavLink = ({ to = "/", children, className, ...props }) => {
          const { pathname } = React.useContext(routerContext);
          const active = pathname === to;
          return React.createElement("a", {
            ...props,
            href: "#" + to,
            className: typeof className === "function" ? className({ isActive: active }) : className,
            "aria-current": active ? "page" : undefined,
            onClick: (event) => {
              event.preventDefault();
              window.location.hash = to;
            },
          }, children);
        };
        window.ReactRouterDOM = {
          BrowserRouter: MemoryRouter,
          MemoryRouter,
          Routes,
          Route,
          Navigate,
          Link,
          NavLink,
          useNavigate: () => React.useContext(routerContext).navigate,
          useParams: () => React.useContext(routeContext).params,
        };

        let source = ${serializedCode};
        const importPattern = /\\bimport[\\t ]+([\\s\\S]*?)[\\t ]+from[\\t ]*(['"])([^'"]+)\\2[\\t ]*;?/g;
        source = source.replace(importPattern, (_statement, bindings, _quote, packageName) => {
          const moduleGlobal = packageName === "react"
            ? "React"
            : packageName === "react-router-dom"
              ? "ReactRouterDOM"
              : null;

          if (!moduleGlobal) {
            if (packageName.startsWith(".") && /\\.css$/i.test(packageName)) {
              return "";
            }
            throw new Error("Preview does not support the generated dependency: " + packageName);
          }

          let importClause = bindings.trim();
          const declarations = [];
          if (!importClause.startsWith("{") && !importClause.startsWith("* as ")) {
            const comma = importClause.indexOf(",");
            const defaultImport = (comma < 0 ? importClause : importClause.slice(0, comma)).trim();
            if (defaultImport && defaultImport !== "React") {
              declarations.push("const " + defaultImport + " = " + moduleGlobal + ";");
            }
            importClause = comma < 0 ? "" : importClause.slice(comma + 1).trim();
          }
          if (importClause.startsWith("{") && importClause.endsWith("}")) {
            const properties = importClause.slice(1, -1).split(",").map((item) => {
              const [exported, local] = item.trim().split(/\\s+as\\s+/);
              return local ? exported + ": " + local : exported;
            }).filter(Boolean);
            if (properties.length) {
              declarations.push("const { " + properties.join(", ") + " } = " + moduleGlobal + ";");
            }
          } else if (importClause.startsWith("* as ")) {
            declarations.push("const " + importClause.slice(5).trim() + " = " + moduleGlobal + ";");
          } else if (importClause) {
            throw new Error("Preview could not read imports from " + packageName);
          }
          return declarations.join("\\n");
        });
        const defaultExport = source.match(
          /\\bexport[\\t ]+default[\\t ]+([A-Za-z_$][\\w$]*)[\\t ]*;?/
        );
        const componentName = defaultExport ? defaultExport[1] : "App";
        source = source.replace(
          /\\bexport[\\t ]+default[\\t ]+[A-Za-z_$][\\w$]*[\\t ]*;?/g,
          ""
        );
        source = source.replace(
          /\\bexport[\\t ]*\\{[^}]*\\bas[\\t ]+default[^}]*\\}[\\t ]*;?/g,
          ""
        );
        const transformed = Babel.transform("const React = window.React;\\n" + source, {
          presets: ["react"],
          sourceType: "script"
        });
        (0, eval)(
          transformed.code +
          "\\nReactDOM.createRoot(document.getElementById('root')).render(React.createElement(" +
          componentName +
          "));"
        );
      } catch (error) {
        const previewError = document.getElementById("preview-error");
        previewError.hidden = false;
        previewError.textContent = "Preview could not compile the generated website: " + error.message;
      }
    </script>
  </body>
</html>`;
}

function App() {
  const [step, setStep] = useState(1);
  const [websiteType, setWebsiteType] = useState("Business");
  const [generatedCode, setGeneratedCode] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const previewRef = useRef(null);

  useEffect(() => {
    if (generatedCode) {
      previewRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [generatedCode]);

  const [formData, setFormData] = useState({
    name: "",
    profession: "",
    about: "",
    services: "",
    skills: "",
    projects: "",
    location: "",
    phone: "",
    email: "",
    style: "",
    colors: "",
    customType: "",
    requirements: "",
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const nextStep = () => {
    setStep(2);
  };

  const generateWebsite = async () => {
    if (isGenerating) {
      return;
    }

    try {
      setIsGenerating(true);
      const websiteData = {
        websiteType,
        ...formData,
      };

      let response;
      try {
        response = await fetch("http://127.0.0.1:8000/generate", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            requirement: `
Website Type: ${websiteData.websiteType}

Name: ${websiteData.name}

Profession / Business Type: ${websiteData.profession}

About:
${websiteData.about}

Services / Skills:
${websiteData.services || websiteData.skills}

Projects:
${websiteData.projects}

Location:
${websiteData.location}

Phone:
${websiteData.phone}

Email:
${websiteData.email}

Website Style:
${websiteData.style}

Preferred Colors:
${websiteData.colors}

Additional Requirements:
${websiteData.requirements}

${websiteData.customType
  ? `Custom Website Type: ${websiteData.customType}`
  : ""}
        `,
          }),
        });
      } catch (error) {
        console.error("Backend connection error:", error);
        alert("Could not connect to the backend. Make sure FastAPI is running.");
        return;
      }

      const responseText = await response.text();
      let result;
      try {
        result = JSON.parse(responseText);
      } catch {
        if (!response.ok) {
          const message =
            `Website generation failed (HTTP ${response.status}). Check the backend terminal for details.`;
          console.error(message, responseText);
          alert(message);
          return;
        }
        console.error("The backend returned an invalid response:", responseText);
        alert("The backend returned an invalid response.");
        return;
      }

      if (!response.ok) {
        const message =
          result.detail ||
          result.message ||
          `Website generation failed (HTTP ${response.status}).`;
        console.error("Website generation error:", message);
        alert(message);
        return;
      }

      if (!result.success) {
        const message = result.message || "Website generation failed.";
        console.error("Website generation error:", message);
        alert(message);
        return;
      }

      if (typeof result.react_code !== "string" || !result.react_code.trim()) {
        console.error("The backend response did not include generated React code.");
        alert("The backend reported success but did not return a website preview.");
        return;
      }

      console.log("Requirements:", result.requirements);
      console.log("Generated React Code:", result.react_code);
      setGeneratedCode(result.react_code);
    } catch (error) {
      console.error("Website generation failed:", error);
      alert(
        error instanceof Error
          ? `Website generation failed: ${error.message}`
          : "Website generation failed. Check the backend terminal for details.",
      );
    } finally {
      setIsGenerating(false);
    }
  };

  const websiteTypes = [
    {
      type: "Business",
      icon: "▣",
      text: "Company, services or product website",
    },
    {
      type: "Portfolio",
      icon: "◆",
      text: "Showcase your work, skills and experience",
    },
    {
      type: "E-commerce",
      icon: "🛒",
      text: "Online store for products and sales",
    },
    {
      type: "Blog",
      icon: "✎",
      text: "Articles, news and content",
    },
    {
      type: "Restaurant",
      icon: "🍽",
      text: "Menu, reservations and restaurant information",
    },
    {
      type: "Agency",
      icon: "◇",
      text: "Creative, marketing or development agency",
    },
    {
      type: "Personal",
      icon: "◎",
      text: "Personal or professional website",
    },
    {
      type: "Other",
      icon: "+",
      text: "Something different",
    },
  ];

  return (
    <div className="app">

      {/* TOP BAR */}
      <header className="topbar">
        <div className="logo">
          <div className="logo-icon">✦</div>
          <span> AI PROJECT</span>
        </div>

        <div className="step-indicator">
          Step {step} of 2
        </div>
      </header>

      <main className="page">
        <div className="content">

          {/* HERO */}
          <div className="hero">

            <div className="badge">
              ✦ AI-Powered Website Builder
            </div>

            <h1>
              Turn your idea into a{" "}
              <span className="gradient-text">
                real website
              </span>
            </h1>

            <p>
              Tell us what you want to build. Our AI agents will
              understand your requirements and generate a React website
              tailored to your information.
            </p>

          </div>

          {/* PROGRESS */}
          <div className="progress">

            <div
              className={`progress-item ${
                step === 1 ? "active" : ""
              }`}
            >
              <div className="progress-number">
                1
              </div>

              Website Type
            </div>

            <div className="progress-line"></div>

            <div
              className={`progress-item ${
                step === 2 ? "active" : ""
              }`}
            >
              <div className="progress-number">
                2
              </div>

              Your Information
            </div>

          </div>

          {/* ========================= */}
          {/* STEP 1 */}
          {/* ========================= */}

          {step === 1 && (
            <div className="card">

              <div className="card-header">
                <h2>
                  What are you building?
                </h2>

                <p>
                  Choose the type of website you want our AI
                  to create.
                </p>
              </div>

              {/* WEBSITE TYPES */}

              <div className="type-grid">

                {websiteTypes.map((item) => (
                  <div
                    key={item.type}
                    className={`type-card ${
                      websiteType === item.type
                        ? "active"
                        : ""
                    }`}
                    onClick={() =>
                      setWebsiteType(item.type)
                    }
                  >

                    <div className="type-icon">
                      {item.icon}
                    </div>

                    <h3>
                      {item.type}
                    </h3>

                    <p>
                      {item.text}
                    </p>

                  </div>
                ))}

              </div>

              {/* CUSTOM WEBSITE TYPE */}

              {websiteType === "Other" && (
                <div
                  className="field"
                  style={{
                    marginBottom: "25px",
                  }}
                >

                  <label>
                    What type of website do you want?
                  </label>

                  <input
                    name="customType"
                    value={formData.customType}
                    onChange={handleChange}
                    placeholder="Example: University portal, hotel booking, fitness app..."
                  />

                </div>
              )}

              {/* GENERAL DESCRIPTION */}

              <div className="field">

                <label>
                  What do you want your website to do?
                </label>

                <textarea
                  name="requirements"
                  value={formData.requirements}
                  onChange={handleChange}
                  placeholder="Example: I want a modern website where customers can learn about my services and contact me."
                />

              </div>

              {/* BUTTON */}

              <div className="actions">

                <div></div>

                <button
                  className="btn btn-primary"
                  onClick={nextStep}
                >
                  Continue →
                </button>

              </div>

            </div>
          )}

          {/* ========================= */}
          {/* STEP 2 */}
          {/* ========================= */}

          {step === 2 && (
            <div className="card">

              <div className="card-header">

                <h2>
                  Tell us about your{" "}
                  {websiteType.toLowerCase()}
                </h2>

                <p>
                  This information will be used by the AI
                  to personalize your website.
                </p>

              </div>

              <div className="form-grid">

                {/* NAME */}

                <div className="field">

                  <label>
                    {websiteType === "Business"
                      ? "Business Name"
                      : websiteType === "Portfolio"
                      ? "Your Name"
                      : "Website / Brand Name"}
                  </label>

                  <input
                    name="name"
                    value={formData.name}
                    onChange={handleChange}
                    placeholder={
                      websiteType === "Business"
                        ? "e.g. Apex Photography"
                        : websiteType === "Portfolio"
                        ? "e.g. Muhammad Adeel"
                        : "e.g. My Website"
                    }
                  />

                </div>

                {/* PROFESSION / TYPE */}

                <div className="field">

                  <label>
                    {websiteType === "Business"
                      ? "Business Type"
                      : websiteType === "Portfolio"
                      ? "Profession / Role"
                      : "Website Category"}
                  </label>

                  <input
                    name="profession"
                    value={formData.profession}
                    onChange={handleChange}
                    placeholder={
                      websiteType === "Business"
                        ? "e.g. Photography Studio"
                        : websiteType === "Portfolio"
                        ? "e.g. Frontend Developer"
                        : "e.g. Online Store"
                    }
                  />

                </div>

                {/* ABOUT */}

                <div className="field full">

                  <label>
                    About
                  </label>

                  <textarea
                    name="about"
                    value={formData.about}
                    onChange={handleChange}
                    placeholder={
                      websiteType === "Business"
                        ? "Tell us about your business..."
                        : websiteType === "Portfolio"
                        ? "Tell us about yourself..."
                        : "Tell us about your website, brand or organization..."
                    }
                  />

                </div>

                {/* SERVICES / SKILLS */}

                <div className="field full">

                  <label>
                    {websiteType === "Business"
                      ? "Services / Products"
                      : websiteType === "Portfolio"
                      ? "Skills"
                      : "Products / Services / Content"}
                  </label>

                  <textarea
                    name={
                      websiteType === "Business"
                        ? "services"
                        : "skills"
                    }
                    value={
                      websiteType === "Business"
                        ? formData.services
                        : formData.skills
                    }
                    onChange={handleChange}
                    placeholder={
                      websiteType === "Business"
                        ? "e.g. Wedding Photography, Product Photography..."
                        : websiteType === "Portfolio"
                        ? "e.g. React, JavaScript, Python..."
                        : "Describe your products, services or content..."
                    }
                  />

                </div>

                {/* LOCATION / PROJECTS */}

                <div className="field">

                  <label>
                    {websiteType === "Business"
                      ? "Location"
                      : websiteType === "Portfolio"
                      ? "Projects"
                      : "Important Information"}
                  </label>

                  <textarea
                    name={
                      websiteType === "Business"
                        ? "location"
                        : "projects"
                    }
                    value={
                      websiteType === "Business"
                        ? formData.location
                        : formData.projects
                    }
                    onChange={handleChange}
                    placeholder={
                      websiteType === "Business"
                        ? "e.g. Lahore, Pakistan"
                        : websiteType === "Portfolio"
                        ? "Describe your projects..."
                        : "Add any important information..."
                    }
                  />

                </div>

                {/* STYLE */}

                <div className="field">

                  <label>
                    Website Style
                  </label>

                  <input
                    name="style"
                    value={formData.style}
                    onChange={handleChange}
                    placeholder="e.g. Modern, premium, minimal"
                  />

                </div>

                {/* PHONE */}

                <div className="field">

                  <label>
                    Phone
                  </label>

                  <input
                    name="phone"
                    value={formData.phone}
                    onChange={handleChange}
                    placeholder="Your contact number"
                  />

                </div>

                {/* EMAIL */}

                <div className="field">

                  <label>
                    Email
                  </label>

                  <input
                    name="email"
                    value={formData.email}
                    onChange={handleChange}
                    placeholder="you@example.com"
                  />

                </div>

                {/* COLORS */}

                <div className="field">

                  <label>
                    Preferred Colors
                  </label>

                  <input
                    name="colors"
                    value={formData.colors}
                    onChange={handleChange}
                    placeholder="e.g. Black & gold, blue & white..."
                  />

                </div>

                {/* ADDITIONAL REQUIREMENTS */}

                <div className="field full">

                  <label>
                    Additional Requirements
                  </label>

                  <textarea
                    name="requirements"
                    value={formData.requirements}
                    onChange={handleChange}
                    placeholder="Tell the AI anything else you want. Example: Add a booking system, customer reviews, dark mode, animations, login system..."
                  />

                </div>

              </div>

              {/* BUTTONS */}

              <div className="actions">

                <button
                  className="btn btn-secondary"
                  onClick={() => setStep(1)}
                >
                  ← Back
                </button>

                <button
                  className="btn btn-primary"
                  onClick={generateWebsite}
                  disabled={isGenerating}
                  aria-busy={isGenerating}
                >
                  {isGenerating ? (
                    <>
                      <span className="loading-spinner" aria-hidden="true" />
                      Generating your website...
                    </>
                  ) : (
                    "Generate Website ✦"
                  )}
                </button>

              </div>

              {isGenerating && (
                <p className="generation-status" role="status" aria-live="polite">
                  AI agents are building your website. This can take a minute...
                </p>
              )}

            </div>
          )}

          {generatedCode && (
            <section className="preview-card" ref={previewRef}>
              <div className="preview-header">
                <div>
                  <span className="preview-badge">Website ready</span>
                  <h2>Your generated website</h2>
                  <p>Here is a live preview. Your generated files are also saved by the backend.</p>
                </div>
              </div>
              <iframe
                className="website-preview"
                title="Generated website preview"
                srcDoc={createPreviewDocument(generatedCode)}
                sandbox="allow-scripts allow-forms"
                referrerPolicy="no-referrer"
              />
            </section>
          )}

        </div>
      </main>
    </div>
  );
}

export default App;