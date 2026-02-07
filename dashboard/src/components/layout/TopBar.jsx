import ThemeToggle from '../ThemeToggle';
import { useAuth } from '../../context/AuthContext';
import { User } from 'lucide-react';

export default function TopBar() {
  const { user } = useAuth(); // User might be null initially if we don't fetch /me

  return (
    <header className="sticky top-0 z-40 flex h-16 w-full items-center justify-between bg-white/80 px-6 backdrop-blur-md border-b border-gray-200 dark:bg-gray-900/80 dark:border-gray-800">
      <div className="flex items-center gap-4">
        <h2 className="text-lg font-semibold text-gray-800 dark:text-white">
          Dashboard
        </h2>
      </div>

      <div className="flex items-center gap-4">
        <ThemeToggle />
        
        <div className="flex items-center gap-2 pl-4 border-l border-gray-200 dark:border-gray-700">
          <div className="h-8 w-8 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 dark:bg-blue-900 dark:text-blue-300">
            <User className="h-5 w-5" />
          </div>
          <div className="hidden md:block">
             {/* Display user email or role if available */}
            <span className="text-sm font-medium text-gray-700 dark:text-gray-200">
              User
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
