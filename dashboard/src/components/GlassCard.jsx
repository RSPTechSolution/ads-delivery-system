import React from 'react';
import clsx from 'clsx';

const GlassCard = ({ children, className }) => {
    return (
        <div
            className={clsx(
                "backdrop-blur-xl bg-white/10 border border-white/20 shadow-xl rounded-2xl p-6",
                className
            )}
        >
            {children}
        </div>
    );
};

export default GlassCard;
