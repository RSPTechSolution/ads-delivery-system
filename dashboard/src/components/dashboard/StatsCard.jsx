import Card from '../ui/Card';
import { ArrowUp, ArrowDown, Minus } from 'lucide-react';
import { clsx } from 'clsx';

export default function StatsCard({ title, value, trend, trendLabel, icon: Icon, color }) {
  return (
    <Card className="relative overflow-hidden">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">{title}</p>
          <h3 className="mt-2 text-2xl font-bold text-gray-900 dark:text-white">{value}</h3>
        </div>
        {Icon && (
          <div className={clsx("rounded-lg p-2 bg-opacity-10 dark:bg-opacity-20", color)}>
            <Icon className={clsx("h-5 w-5", color ? color.replace('bg-', 'text-') : 'text-gray-500')} />
          </div>
        )}
      </div>
      
      {trend !== undefined && (
        <div className="mt-4 flex items-center text-sm">
          {trend > 0 ? (
            <ArrowUp className="mr-1 h-4 w-4 text-green-500" />
          ) : trend < 0 ? (
            <ArrowDown className="mr-1 h-4 w-4 text-red-500" />
          ) : (
            <Minus className="mr-1 h-4 w-4 text-gray-400" />
          )}
          <span
            className={clsx(
              "font-medium",
              trend > 0 ? "text-green-500" : trend < 0 ? "text-red-500" : "text-gray-500"
            )}
          >
            {Math.abs(trend)}%
          </span>
          <span className="ml-2 text-gray-500 dark:text-gray-400">{trendLabel}</span>
        </div>
      )}
    </Card>
  );
}
