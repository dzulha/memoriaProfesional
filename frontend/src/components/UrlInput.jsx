function UrlInput({ id, label, name, onChange, placeholder, value }) {
  return (
    <div className="url-input">
      <label className="job-link-form__label" htmlFor={id}>
        {label}
      </label>
      <input
        id={id}
        name={name}
        type="url"
        className="job-link-form__input job-link-form__input--standalone"
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        autoComplete="off"
      />
    </div>
  )
}

export default UrlInput
