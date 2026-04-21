import React from "react";

export default function SkeletonLoader() {
  return (
    <div className="animate-pulse max-w-3xl">
      <div className="h-6 bg-[#0c1720] rounded-sm w-1/3 mb-4"></div>
      <div className="space-y-3">
        <div className="h-3 bg-[#0c1720] rounded-sm w-full"></div>
        <div className="h-3 bg-[#0c1720] rounded-sm w-5/6"></div>
        <div className="h-3 bg-[#0c1720] rounded-sm w-2/3"></div>
      </div>
    </div>
  );
}