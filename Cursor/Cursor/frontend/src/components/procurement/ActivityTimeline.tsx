"use client";

import { ActivityTimelineItem } from "@/types/vendor";

interface ActivityTimelineProps {
  timeline: ActivityTimelineItem[];
}

export default function ActivityTimeline({ timeline }: ActivityTimelineProps) {
  if (!timeline || timeline.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-6 text-center">
        <p className="text-sm text-gray-500">No activity recorded yet</p>
      </div>
    );
  }

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6">
      <h4 className="text-lg font-semibold text-gray-900 mb-4">
        Activity Timeline
      </h4>
      <div className="space-y-4">
        {timeline.map((item, idx) => (
          <div key={idx} className="flex">
            {/* Timeline dot */}
            <div className="flex flex-col items-center mr-4">
              <div className="w-3 h-3 bg-blue-600 rounded-full"></div>
              {idx < timeline.length - 1 && (
                <div className="w-0.5 h-full bg-gray-300 mt-1"></div>
              )}
            </div>

            {/* Timeline content */}
            <div className="flex-1 pb-6">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="text-sm font-semibold text-gray-900">
                    {item.event}
                  </div>
                  <div className="text-sm text-gray-600 mt-1">
                    {item.description}
                  </div>
                  {item.user && (
                    <div className="text-xs text-gray-500 mt-1">
                      by {item.user}
                    </div>
                  )}
                </div>
                <div className="text-xs text-gray-500 ml-4 whitespace-nowrap">
                  {new Date(item.timestamp).toLocaleString()}
                </div>
              </div>

              {/* Metadata */}
              {item.metadata && Object.keys(item.metadata).length > 0 && (
                <div className="mt-2 bg-gray-50 rounded p-2">
                  <div className="text-xs text-gray-600">
                    {Object.entries(item.metadata).map(([key, value]) => (
                      <div key={key}>
                        <strong>{key}:</strong> {String(value)}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

