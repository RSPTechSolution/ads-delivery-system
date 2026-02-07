import { clsx } from 'clsx';
import { ArrowUp, ArrowDown, Minus } from 'lucide-react';

export default function ShareTable({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="text-center p-8 text-gray-500">
        No campaign data available.
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-gray-200 bg-white shadow-sm dark:border-gray-800 dark:bg-gray-900">
      <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-800">
        <thead className="bg-gray-50 dark:bg-gray-800/50">
          <tr>
            <th scope="col" className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 dark:text-gray-400">
              Campaign Name
            </th>
            <th scope="col" className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500 dark:text-gray-400">
              Promised Share
            </th>
            <th scope="col" className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500 dark:text-gray-400">
              Delivered Share
            </th>
            <th scope="col" className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500 dark:text-gray-400">
              Impressions
            </th>
            <th scope="col" className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500 dark:text-gray-400">
              Delta
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white dark:divide-gray-800 dark:bg-gray-900">
          {data.map((row, index) => {
             // Logic: Green = on target / under-delivered, Red = over-delivered
             // Delta = Delivered - Promised
             // If Delta > 0 (Over delivered) -> Red
             // If Delta <= 0 (Under delivered / On target) -> Green
             const isOverDelivered = row.delta > 0;
             const deltaColor = isOverDelivered ? 'text-red-500' : 'text-green-500';

            return (
              <tr key={index} className="transition-colors hover:bg-gray-50 dark:hover:bg-gray-800/50">
                <td className="whitespace-nowrap px-6 py-4 text-sm font-medium text-gray-900 dark:text-white">
                  {row.campaign_name}
                </td>
                <td className="whitespace-nowrap px-6 py-4 text-right text-sm text-gray-500 dark:text-gray-400">
                  {row.promised_share.toFixed(1)}%
                </td>
                <td className="whitespace-nowrap px-6 py-4 text-right text-sm text-gray-900 dark:text-white font-medium">
                  {row.delivered_share}%
                </td>
                <td className="whitespace-nowrap px-6 py-4 text-right text-sm text-gray-500 dark:text-gray-400">
                  {row.impressions.toLocaleString()}
                </td>
                <td className={clsx("whitespace-nowrap px-6 py-4 text-right text-sm font-bold flex justify-end items-center gap-1", deltaColor)}>
                   {row.delta > 0 ? <ArrowUp className="h-4 w-4" /> : row.delta < 0 ? <ArrowDown className="h-4 w-4" /> : <Minus className="h-4 w-4" />}
                   {Math.abs(row.delta).toFixed(2)}%
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
