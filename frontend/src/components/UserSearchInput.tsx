import { useState, useEffect, useRef } from "react";
import { Search, User as UserIcon, X } from "lucide-react";
import { usersApi } from "../api/users";
import type { User } from "../types";

interface Props {
  value: string;           // UUID sélectionné
  onChange: (id: string) => void;
  placeholder?: string;
  error?: string;
}

export default function UserSearchInput({ value, onChange, placeholder = "Rechercher une partie...", error }: Props) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<User[]>([]);
  const [selected, setSelected] = useState<User | null>(null);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  // Recherche avec debounce
  useEffect(() => {
    if (query.length < 2) {
      setResults([]);
      return;
    }
    setLoading(true);
    const timer = setTimeout(async () => {
      try {
        const users = await usersApi.search(query);
        setResults(users);
        setOpen(true);
      } catch {
        setResults([]);
      } finally {
        setLoading(false);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [query]);

  // Ferme le dropdown si clic extérieur
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleSelect = (user: User) => {
    setSelected(user);
    onChange(user.id);
    setQuery("");
    setOpen(false);
  };

  const handleClear = () => {
    setSelected(null);
    onChange("");
    setQuery("");
  };

  const roleLabel: Record<string, string> = {
    huissier: "Huissier",
    greffier: "Greffier",
    partie: "Partie",
  };

  if (selected) {
    return (
      <div className={`flex items-center gap-3 border rounded-lg px-3 py-2 bg-navy-50 ${error ? "border-red-400" : "border-navy-300"}`}>
        <UserIcon className="w-4 h-4 text-navy-600 shrink-0" />
        <div className="flex-1 min-w-0">
          <p className="font-medium text-navy-900 text-sm">{selected.full_name}</p>
          <p className="text-xs text-gray-500">{selected.email} · {roleLabel[selected.role]}</p>
        </div>
        <button type="button" onClick={handleClear} className="text-gray-400 hover:text-red-500 transition-colors">
          <X className="w-4 h-4" />
        </button>
      </div>
    );
  }

  return (
    <div ref={containerRef} className="relative">
      <div className={`flex items-center gap-2 border rounded-lg px-3 py-2 ${error ? "border-red-400" : "border-gray-300"} focus-within:ring-2 focus-within:ring-navy-500 focus-within:border-transparent`}>
        <Search className="w-4 h-4 text-gray-400 shrink-0" />
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={placeholder}
          className="flex-1 outline-none text-sm bg-transparent"
        />
        {loading && (
          <div className="w-4 h-4 border-2 border-navy-400 border-t-transparent rounded-full animate-spin" />
        )}
      </div>

      {open && results.length > 0 && (
        <ul className="absolute z-50 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg max-h-48 overflow-y-auto">
          {results.map((user) => (
            <li key={user.id}>
              <button
                type="button"
                onClick={() => handleSelect(user)}
                className="w-full flex items-center gap-3 px-4 py-2.5 hover:bg-navy-50 transition-colors text-left"
              >
                <UserIcon className="w-4 h-4 text-navy-400 shrink-0" />
                <div className="min-w-0">
                  <p className="text-sm font-medium text-navy-900 truncate">{user.full_name}</p>
                  <p className="text-xs text-gray-500 truncate">{user.email} · {roleLabel[user.role] ?? user.role}</p>
                </div>
              </button>
            </li>
          ))}
        </ul>
      )}

      {open && query.length >= 2 && results.length === 0 && !loading && (
        <div className="absolute z-50 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg px-4 py-3 text-sm text-gray-500">
          Aucun utilisateur trouvé pour « {query} »
        </div>
      )}
    </div>
  );
}
