# Toast Utilities Documentation

## Overview

The toast utilities provide a comprehensive notification system for the AI Secretary application. It includes a custom toast manager, React components, and utility functions for common use cases.

## Features

- **Custom Toast Manager**: Singleton-based toast management
- **React Integration**: Hooks and components for React applications
- **Promise Support**: Automatic loading/success/error states
- **Utility Functions**: Pre-built functions for common patterns
- **Fallback Support**: Graceful degradation when toast library is unavailable
- **Accessibility**: ARIA labels and screen reader support
- **Customization**: Configurable duration, position, theme, and actions

## Basic Usage

### Import

```typescript
import toast from '../utils/toast'
import { toastUtils } from '../utils/toast'
```

### Basic Toast Functions

```typescript
// Success toast
toast.success('Operation completed successfully!')

// Error toast
toast.error('Something went wrong!')

// Warning toast
toast.warning('Please check your input')

// Info toast
toast.info('Here is some information')
```

### Promise-based Toasts

```typescript
const apiCall = fetch('/api/v1/data')

await toast.promise(apiCall, {
	loading: 'Loading data...',
	success: 'Data loaded successfully!',
	error: 'Failed to load data'
})
```

### Custom Options

```typescript
toast.success('Custom toast!', {
	duration: 6000,           // 6 seconds
	position: 'top-left',    // Position on screen
	theme: 'dark',           // Theme
	action: {                // Action button
		label: 'Undo',
		onClick: () => console.log('Undo clicked')
	}
})
```

## Utility Functions

### API Calls

```typescript
const promise = fetch('/api/v1/data')
await toastUtils.apiCall(promise, 'Data loaded successfully!')
```

### Form Submission

```typescript
const promise = fetch('/api/v1/submit', { method: 'POST' })
await toastUtils.formSubmit(promise, 'Form submitted successfully!')
```

### File Upload

```typescript
const promise = fetch('/api/v1/upload', { method: 'POST' })
await toastUtils.fileUpload(promise, 'document.pdf')
```

### Data Operations

```typescript
// Save data
const savePromise = fetch('/api/v1/save', { method: 'PUT' })
await toastUtils.dataSave(savePromise, 'user profile')

// Delete data
const deletePromise = fetch('/api/v1/delete', { method: 'DELETE' })
await toastUtils.dataDelete(deletePromise, 'task')
```

### Error Handling

```typescript
// Network errors
toastUtils.networkError(error)

// Validation errors
const errors = {
	email: ['Email is required'],
	password: ['Password must be at least 8 characters']
}
toastUtils.validationError(errors)
```

### Clipboard Operations

```typescript
await toastUtils.copyToClipboard('Hello World!', 'text')
```

## React Integration

### ToastContainer Component

Add the ToastContainer to your main layout:

```tsx
import ToastContainer from '../components/ToastContainer'

function App() {
	return (
		<div>
			{/* Your app content */}
			<ToastContainer />
		</div>
	)
}
```

### useToast Hook

```tsx
import { useToast } from '../utils/toast'

function MyComponent() {
	const { toasts, toast } = useToast()
	
	return (
		<div>
			<button onClick={() => toast.success('Hello!')}>
				Show Toast
			</button>
			<p>Active toasts: {toasts.length}</p>
		</div>
	)
}
```

## Configuration Options

### ToastOptions Interface

```typescript
interface ToastOptions {
	duration?: number                                    // Auto-dismiss time (ms)
	position?: 'top' | 'bottom' | 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right'
	theme?: 'light' | 'dark' | 'auto'                  // Theme
	className?: string                                  // Custom CSS classes
	icon?: string                                       // Custom icon
	action?: {                                          // Action button
		label: string
		onClick: () => void
	}
}
```

### Default Values

- **duration**: 4000ms (4 seconds)
- **position**: 'top-right'
- **theme**: 'auto' (follows system theme)

## Toast Types

### Success Toast
- **Icon**: ✅
- **Color**: Green
- **Use case**: Successful operations, confirmations

### Error Toast
- **Icon**: ❌
- **Color**: Red
- **Use case**: Errors, failures, validation issues

### Warning Toast
- **Icon**: ⚠️
- **Color**: Yellow
- **Use case**: Warnings, important notices

### Info Toast
- **Icon**: ℹ️
- **Color**: Blue
- **Use case**: Information, tips, general messages

## Advanced Usage

### Custom Toast Manager

```typescript
import { ToastManager } from '../utils/toast'

const customToastManager = new ToastManager()

// Subscribe to toast changes
const unsubscribe = customToastManager.subscribe((toasts) => {
	console.log('Current toasts:', toasts)
})

// Clean up subscription
unsubscribe()
```

### Fallback Implementation

When the main toast system is unavailable, the fallback implementation provides console logging:

```typescript
import { fallbackToast } from '../utils/toast'

fallbackToast.success('This will log to console')
fallbackToast.error('This will log to console')
```

## Best Practices

### 1. Use Appropriate Toast Types
- **Success**: For completed actions
- **Error**: For failures and errors
- **Warning**: For important notices
- **Info**: For general information

### 2. Keep Messages Concise
```typescript
// Good
toast.success('Task completed')

// Avoid
toast.success('Your task has been completed successfully and saved to the database')
```

### 3. Use Promise-based Toasts for Async Operations
```typescript
// Good
await toast.promise(apiCall, {
	loading: 'Saving...',
	success: 'Saved!',
	error: 'Save failed'
})

// Avoid
toast.info('Saving...')
try {
	await apiCall()
	toast.success('Saved!')
} catch (error) {
	toast.error('Save failed')
}
```

### 4. Provide Action Buttons for Important Operations
```typescript
toast.success('File deleted', {
	action: {
		label: 'Undo',
		onClick: () => restoreFile()
	}
})
```

### 5. Handle Errors Gracefully
```typescript
try {
	await someOperation()
	toast.success('Operation completed')
} catch (error) {
	toastUtils.networkError(error)
}
```

## Accessibility

The toast system includes accessibility features:

- **ARIA labels**: `role="alert"` and `aria-live="polite"`
- **Screen reader support**: Announcements for new toasts
- **Keyboard navigation**: Close buttons are focusable
- **High contrast**: Colors work in both light and dark themes

## Browser Support

- **Modern browsers**: Full support
- **Older browsers**: Fallback to console logging
- **Mobile**: Touch-friendly close buttons
- **Screen readers**: Full accessibility support

## Performance Considerations

- **Singleton pattern**: Only one toast manager instance
- **Automatic cleanup**: Toasts are automatically removed
- **Memory efficient**: Minimal memory footprint
- **Debounced updates**: Prevents excessive re-renders

## Troubleshooting

### Toasts Not Appearing
1. Ensure ToastContainer is added to your layout
2. Check that the toast utility is imported correctly
3. Verify the component is mounted

### Styling Issues
1. Check Tailwind CSS is properly configured
2. Verify dark mode classes are available
3. Ensure custom CSS doesn't conflict

### Promise Toasts Not Working
1. Ensure the promise is properly awaited
2. Check that the promise resolves/rejects correctly
3. Verify error handling is in place

## Examples

See `ToastExample.tsx` for comprehensive usage examples including:
- Basic toast functions
- Promise-based toasts
- Utility function usage
- Custom options
- Error handling
- Clipboard operations
