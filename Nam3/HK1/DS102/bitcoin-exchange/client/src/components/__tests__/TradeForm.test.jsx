import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import TradeForm from '../TradeForm';

describe('TradeForm', () => {
    it('renders correctly', () => {
        render(<TradeForm price={50000} onTrade={() => {}} />);
        expect(screen.getByText('Buy BTC')).toBeTruthy();
        expect(screen.getByLabelText('Price (USD)').value).toBe('50000.00');
    });

    it('updates amount input', () => {
        render(<TradeForm price={50000} onTrade={() => {}} />);
        const input = screen.getByLabelText('Amount (BTC)');
        fireEvent.change(input, { target: { value: '0.5' } });
        expect(input.value).toBe('0.5');
    });

    it('calculates total correctly', () => {
        render(<TradeForm price={50000} onTrade={() => {}} />);
        const input = screen.getByLabelText('Amount (BTC)');
        fireEvent.change(input, { target: { value: '2' } });
        expect(screen.getByLabelText('Total (USD)').value).toBe('100000.00');
    });

    it('calls onTrade when submitted', () => {
        const handleTrade = vi.fn();
        render(<TradeForm price={50000} onTrade={handleTrade} />);
        
        const input = screen.getByLabelText('Amount (BTC)');
        fireEvent.change(input, { target: { value: '1' } });
        
        const button = screen.getByText('Buy BTC');
        fireEvent.click(button);

        expect(handleTrade).toHaveBeenCalledWith('buy', '1', 50000);
    });

    it('does not submit if amount is empty', () => {
        const handleTrade = vi.fn();
        render(<TradeForm price={50000} onTrade={handleTrade} />);
        
        const button = screen.getByText('Buy BTC');
        fireEvent.click(button);

        expect(handleTrade).not.toHaveBeenCalled();
    });
});
