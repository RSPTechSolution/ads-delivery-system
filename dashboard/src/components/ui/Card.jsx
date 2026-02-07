import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export default function Card({ className, children, ...props }) {
  return (
    <div
      className={twMerge(
        clsx(
          'rounded-xl border border-gray-200 bg-white p-6 shadow-sm transition-all hover:shadow-md dark:border-gray-800 dark:bg-gray-900',
          className
        )
      )}
      {...props}
    >
      {children}
    </div>
  );
}
